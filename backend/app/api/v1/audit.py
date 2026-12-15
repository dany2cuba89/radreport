from typing import List, Optional
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user, require_role
from app.database import get_db
from app.models import AuditLog, User, UserRole
from app.schemas import AuditLogResponse

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("", response_model=List[AuditLogResponse])
async def list_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    entity_type: Optional[str] = Query(None, description="Filter by entity type (Study, Patient, etc.)"),
    entity_id: Optional[UUID] = Query(None, description="Filter by entity ID"),
    action: Optional[str] = Query(None, description="Filter by action (create, update, delete, sign, view)"),
    user_id: Optional[UUID] = Query(None, description="Filter by user ID"),
    date_from: Optional[datetime] = Query(None, description="Filter from date"),
    date_to: Optional[datetime] = Query(None, description="Filter to date"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN, UserRole.ESPECIALISTA))
):
    query = select(AuditLog).options(selectinload(AuditLog.user))
    
    if entity_type:
        query = query.where(AuditLog.entity_type == entity_type)
    if entity_id:
        query = query.where(AuditLog.entity_id == entity_id)
    if action:
        query = query.where(AuditLog.action == action)
    if user_id:
        query = query.where(AuditLog.user_id == user_id)
    if date_from:
        query = query.where(AuditLog.created_at >= date_from)
    if date_to:
        query = query.where(AuditLog.created_at <= date_to)
    
    query = query.offset(skip).limit(limit).order_by(AuditLog.created_at.desc())
    result = await db.execute(query)
    logs = result.scalars().all()
    return [AuditLogResponse.model_validate(log) for log in logs]


@router.get("/entity/{entity_type}/{entity_id}", response_model=List[AuditLogResponse])
async def get_entity_audit_logs(
    entity_type: str,
    entity_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN, UserRole.ESPECIALISTA, UserRole.RESIDENTE, UserRole.TECNICO))
):
    """Get audit logs for a specific entity (e.g., a Study)."""
    query = select(AuditLog).options(selectinload(AuditLog.user)).where(
        AuditLog.entity_type == entity_type,
        AuditLog.entity_id == entity_id
    ).order_by(AuditLog.created_at.desc())
    
    result = await db.execute(query)
    logs = result.scalars().all()
    return [AuditLogResponse.model_validate(log) for log in logs]


@router.get("/stats")
async def get_audit_stats(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN))
):
    """Get audit log statistics."""
    total = await db.execute(select(func.count(AuditLog.id)))
    
    by_action = await db.execute(
        select(AuditLog.action, func.count(AuditLog.id)).group_by(AuditLog.action)
    )
    
    by_entity = await db.execute(
        select(AuditLog.entity_type, func.count(AuditLog.id)).group_by(AuditLog.entity_type)
    )
    
    recent = await db.execute(
        select(func.count(AuditLog.id)).where(
            AuditLog.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        )
    )
    
    return {
        "total": total.scalar() or 0,
        "today": recent.scalar() or 0,
        "by_action": dict(by_action.all()),
        "by_entity": dict(by_entity.all()),
    }