"""
Audit logging service for RadReport.
Creates audit log entries for important system actions.
"""
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from enum import Enum
from sqlalchemy.ext.asyncio import AsyncSession
import json

from app.models import AuditLog, User


def _json_serializable(obj: Any) -> Any:
    """Convert UUID, datetime, enum and other non-serializable objects to JSON-serializable types."""
    if isinstance(obj, UUID):
        return str(obj)
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, dict):
        return {k: _json_serializable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_serializable(v) for v in obj]
    return obj


async def create_audit_log(
    db: AsyncSession,
    entity_type: str,
    entity_id: UUID,
    action: str,
    user: Optional[User] = None,
    old_values: Optional[Dict[str, Any]] = None,
    new_values: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AuditLog:
    """
    Create an audit log entry.
    
    Args:
        db: Database session
        entity_type: Type of entity (Study, Patient, Template, User, etc.)
        entity_id: UUID of the entity
        action: Action performed (create, update, delete, sign, login, logout, etc.)
        user: User who performed the action (None for system actions)
        old_values: Previous values (for updates)
        new_values: New values (for creates/updates)
        ip_address: Client IP address
        user_agent: Client user agent
    
    Returns:
        Created AuditLog object
    """
    # Convert UUIDs and other non-serializable types to strings
    old_values_serialized = _json_serializable(old_values) if old_values else None
    new_values_serialized = _json_serializable(new_values) if new_values else None
    
    audit_log = AuditLog(
        user_id=user.id if user else None,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        old_values=old_values_serialized,
        new_values=new_values_serialized,
        ip_address=ip_address,
        user_agent=user_agent,
        created_at=datetime.utcnow(),
    )
    db.add(audit_log)
    await db.flush()
    return audit_log


async def log_study_action(
    db: AsyncSession,
    study_id: UUID,
    action: str,
    user: User,
    old_values: Optional[Dict[str, Any]] = None,
    new_values: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AuditLog:
    """Log a study-related action."""
    return await create_audit_log(
        db=db,
        entity_type="Study",
        entity_id=study_id,
        action=action,
        user=user,
        old_values=old_values,
        new_values=new_values,
        ip_address=ip_address,
        user_agent=user_agent,
    )


async def log_patient_action(
    db: AsyncSession,
    patient_id: UUID,
    action: str,
    user: User,
    old_values: Optional[Dict[str, Any]] = None,
    new_values: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AuditLog:
    """Log a patient-related action."""
    return await create_audit_log(
        db=db,
        entity_type="Patient",
        entity_id=patient_id,
        action=action,
        user=user,
        old_values=old_values,
        new_values=new_values,
        ip_address=ip_address,
        user_agent=user_agent,
    )


async def log_template_action(
    db: AsyncSession,
    template_id: UUID,
    action: str,
    user: User,
    old_values: Optional[Dict[str, Any]] = None,
    new_values: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AuditLog:
    """Log a template-related action."""
    return await create_audit_log(
        db=db,
        entity_type="Template",
        entity_id=template_id,
        action=action,
        user=user,
        old_values=old_values,
        new_values=new_values,
        ip_address=ip_address,
        user_agent=user_agent,
    )


async def log_user_action(
    db: AsyncSession,
    target_user_id: UUID,
    action: str,
    user: User,
    old_values: Optional[Dict[str, Any]] = None,
    new_values: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AuditLog:
    """Log a user management action."""
    return await create_audit_log(
        db=db,
        entity_type="User",
        entity_id=target_user_id,
        action=action,
        user=user,
        old_values=old_values,
        new_values=new_values,
        ip_address=ip_address,
        user_agent=user_agent,
    )


async def log_auth_action(
    db: AsyncSession,
    action: str,
    user: Optional[User] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AuditLog:
    """Log authentication actions (login, logout, failed_login)."""
    return await create_audit_log(
        db=db,
        entity_type="Auth",
        entity_id=user.id if user else UUID(int=0),
        action=action,
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
    )