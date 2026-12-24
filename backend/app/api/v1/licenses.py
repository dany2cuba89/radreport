"""
License management API endpoints.
Admin only - for license activation, renewal, and status.
"""
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_admin
from app.database import get_db
from app.models import User, License, LicenseStatus, UserRole
from app.services.license import get_license_manager, LicensePayload

router = APIRouter(prefix="/licenses", tags=["licenses"])


class LicenseCreate(BaseModel):
    hospital_name: str
    hospital_code: str
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    expires_in_days: int = 365
    max_users: int = 50
    max_studies_per_month: int = 10000
    modules_enabled: Optional[list[str]] = None
    hardware_id: Optional[str] = None


class LicenseResponse(BaseModel):
    id: str
    hospital_name: str
    hospital_code: str
    contact_email: Optional[str]
    contact_phone: Optional[str]
    license_key: str
    issued_at: datetime
    expires_at: datetime
    status: str
    max_users: int
    max_studies_per_month: int
    modules_enabled: Optional[list[str]]
    hardware_id: Optional[str]
    signature: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LicenseStatusResponse(BaseModel):
    valid: bool
    status: str
    message: str
    days_remaining: int
    hospital_name: Optional[str] = None
    hospital_code: Optional[str] = None
    expires_at: Optional[str] = None
    max_users: Optional[int] = None
    max_studies_per_month: Optional[int] = None
    modules_enabled: Optional[list[str]] = None


class LicenseRenew(BaseModel):
    additional_days: int = 365


@router.get("/status", response_model=LicenseStatusResponse)
async def get_license_status(current_user: User = Depends(get_current_user)):
    """Get current license status (any authenticated user)."""
    manager = get_license_manager()
    status_info = manager.check_license_validity()
    return LicenseStatusResponse(**status_info)


@router.get("", response_model=list[LicenseResponse])
async def list_licenses(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """List all licenses (admin only)."""
    licenses = db.query(License).order_by(License.created_at.desc()).all()
    return licenses


@router.post("", response_model=LicenseResponse, status_code=status.HTTP_201_CREATED)
async def create_license(
    data: LicenseCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Create a new license (admin only - for vendor use)."""
    # Check if hospital_code already has active license
    existing = db.query(License).filter(
        License.hospital_code == data.hospital_code,
        License.status.in_([LicenseStatus.ACTIVE, LicenseStatus.PENDING])
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe una licencia activa/pendiente para el código {data.hospital_code}"
        )
    
    manager = get_license_manager()
    license_obj = manager.create_license(
        hospital_name=data.hospital_name,
        hospital_code=data.hospital_code,
        contact_email=str(data.contact_email) if data.contact_email else None,
        contact_phone=data.contact_phone,
        expires_in_days=data.expires_in_days,
        max_users=data.max_users,
        max_studies_per_month=data.max_studies_per_month,
        modules_enabled=data.modules_enabled,
        hardware_id=data.hardware_id,
    )
    return license_obj


@router.get("/{license_id}", response_model=LicenseResponse)
async def get_license(
    license_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Get license details (admin only)."""
    license_obj = db.query(License).filter(License.id == license_id).first()
    if not license_obj:
        raise HTTPException(status_code=404, detail="Licencia no encontrada")
    return license_obj


@router.post("/{license_id}/renew", response_model=LicenseResponse)
async def renew_license(
    license_id: str,
    data: LicenseRenew,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Renew a license (admin only)."""
    manager = get_license_manager()
    license_obj = manager.renew_license(license_id, data.additional_days)
    if not license_obj:
        raise HTTPException(status_code=404, detail="Licencia no encontrada")
    return license_obj


@router.post("/{license_id}/revoke", response_model=LicenseResponse)
async def revoke_license(
    license_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Revoke a license (admin only)."""
    license_obj = db.query(License).filter(License.id == license_id).first()
    if not license_obj:
        raise HTTPException(status_code=404, detail="Licencia no encontrada")
    
    license_obj.status = LicenseStatus.REVOKED
    license_obj.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(license_obj)
    return license_obj


@router.get("/public-key")
async def get_public_key(current_user: User = Depends(require_admin)):
    """Get RSA public key for license verification (admin only)."""
    manager = get_license_manager()
    return {"public_key": manager.get_public_key_pem()}


@router.post("/validate-key")
async def validate_license_key(
    license_key: str,
    current_user: User = Depends(require_admin),
):
    """Validate a license key without saving (admin only)."""
    manager = get_license_manager()
    is_valid, error, payload = manager.validate_license(license_key)
    return {
        "valid": is_valid,
        "error": error,
        "payload": payload.to_dict() if payload else None,
    }