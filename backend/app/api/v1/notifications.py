from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user, get_current_active_user_ws
from app.database import get_db
from app.models import Notification, User, UserRole

router = APIRouter(prefix="", tags=["notifications"])


@router.get("", response_model=List[dict])
async def list_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    unread_only: bool = Query(False),
    type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user_ws)
):
    """List notifications for current user"""
    query = select(Notification).where(Notification.user_id == current_user.id)

    if unread_only:
        query = query.where(Notification.read == False)
    if type:
        query = query.where(Notification.type == type)

    query = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    notifications = result.scalars().all()

    return [
        {
            "id": str(n.id),
            "type": n.type,
            "title": n.title,
            "message": n.message,
            "related_entity_type": n.related_entity_type,
            "related_entity_id": str(n.related_entity_id) if n.related_entity_id else None,
            "read": n.read,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
        for n in notifications
    ]


@router.get("/unread-count")
async def get_unread_count(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user_ws)
):
    """Get count of unread notifications"""
    result = await db.execute(
        select(func.count(Notification.id)).where(
            and_(Notification.user_id == current_user.id, Notification.read == False)
        )
    )
    count = result.scalar() or 0
    return {"unread_count": count}


@router.patch("/{notification_id}/read")
async def mark_as_read(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user_ws)
):
    """Mark a notification as read"""
    notification = await db.get(Notification, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notificación no encontrada")
    if notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="No tiene permiso para esta notificación")

    notification.read = True
    await db.commit()
    return {"ok": True}


@router.patch("/read-all")
async def mark_all_as_read(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user_ws)
):
    """Mark all notifications as read"""
    await db.execute(
        Notification.__table__.update()
        .where(and_(Notification.user_id == current_user.id, Notification.read == False))
        .values(read=True)
    )
    await db.commit()
    return {"ok": True}


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user_ws)
):
    """Delete a notification"""
    notification = await db.get(Notification, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notificación no encontrada")
    if notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="No tiene permiso para esta notificación")

    await db.delete(notification)
    await db.commit()
    return {"ok": True}


# SSE endpoint for real-time notifications
@router.get("/stream")
async def notifications_stream(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user_ws)
):
    """Server-Sent Events stream for real-time notifications"""
    import asyncio
    import json
    from asyncio import Queue

    # Create a queue for this connection
    queue: Queue = Queue()

    # Track active connections (in production, use Redis pub/sub)
    if not hasattr(notifications_stream, "connections"):
        notifications_stream.connections = {}
    if current_user.id not in notifications_stream.connections:
        notifications_stream.connections[current_user.id] = []
    notifications_stream.connections[current_user.id].append(queue)

    async def event_generator():
        try:
            # Send initial unread count
            result = await db.execute(
                select(func.count(Notification.id)).where(
                    and_(Notification.user_id == current_user.id, Notification.read == False)
                )
            )
            count = result.scalar() or 0
            yield f"data: {json.dumps({'type': 'unread_count', 'count': count})}\n\n"

            while True:
                try:
                    # Wait for notification with timeout
                    event = await asyncio.wait_for(queue.get(), timeout=30.0)
                    yield f"data: {json.dumps(event)}\n\n"
                except asyncio.TimeoutError:
                    # Send heartbeat
                    yield f": heartbeat\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            # Clean up connection
            if current_user.id in notifications_stream.connections:
                if queue in notifications_stream.connections[current_user.id]:
                    notifications_stream.connections[current_user.id].remove(queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


# Helper function to send notifications (called from other endpoints)
async def send_notification(
    db: AsyncSession,
    user_id: UUID,
    type: str,
    title: str,
    message: str = None,
    related_entity_type: str = None,
    related_entity_id: UUID = None
):
    """Create and broadcast a notification to a user"""
    notification = Notification(
        user_id=user_id,
        type=type,
        title=title,
        message=message,
        related_entity_type=related_entity_type,
        related_entity_id=related_entity_id,
    )
    db.add(notification)
    await db.commit()
    await db.refresh(notification)

    # Broadcast to SSE connections if any
    if hasattr(notifications_stream, "connections") and user_id in notifications_stream.connections:
        event = {
            "type": "notification",
            "notification": {
                "id": str(notification.id),
                "type": notification.type,
                "title": notification.title,
                "message": notification.message,
                "related_entity_type": notification.related_entity_type,
                "related_entity_id": str(notification.related_entity_id) if notification.related_entity_id else None,
                "read": notification.read,
                "created_at": notification.created_at.isoformat() if notification.created_at else None,
            }
        }
        import json
        for queue in notifications_stream.connections[user_id]:
            await queue.put(event)

    return notification


# Cron job helper: check license expiry and notify admins
async def check_license_expiry(db: AsyncSession):
    """Check for licenses expiring soon and notify admins"""
    from app.models import License, LicenseStatus
    from app.auth import get_password_hash  # just to import User

    # Find licenses expiring in 7 days
    expiry_threshold = datetime.utcnow() + timedelta(days=7)
    result = await db.execute(
        select(License).where(
            and_(
                License.status == LicenseStatus.ACTIVE,
                License.expires_at <= expiry_threshold,
                License.expires_at > datetime.utcnow()
            )
        )
    )
    expiring_licenses = result.scalars().all()

    # Get all admins
    admin_result = await db.execute(select(User).where(User.role == UserRole.ADMIN))
    admins = admin_result.scalars().all()

    for license in expiring_licenses:
        days_left = (license.expires_at - datetime.utcnow()).days
        for admin in admins:
            await send_notification(
                db=db,
                user_id=admin.id,
                type="license_expiring",
                title="Licencia próxima a expirar",
                message=f"La licencia de {license.hospital_name} expira en {days_left} días ({license.expires_at.strftime('%d/%m/%Y')})",
                related_entity_type="License",
                related_entity_id=license.id
            )