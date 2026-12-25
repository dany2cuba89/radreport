from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum
from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field

from app.config import get_settings


# Enums (matching DB)
class UserRole(str, Enum):
    ADMIN = "admin"
    ESPECIALISTA = "especialista"
    RESIDENTE = "residente"
    TECNICO = "tecnico"


class StudyStatus(str, Enum):
    RECIBIDO = "recibido"
    REVISADO = "revisado"
    APROBADO = "aprobado"


class Modality(str, Enum):
    CT = "CT"
    MR = "MR"
    CR = "CR"
    DX = "DX"
    MG = "MG"
    US = "US"
    XA = "XA"
    RF = "RF"
    NM = "NM"
    PT = "PT"
    RT = "RT"
    OT = "OT"


# User schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    email: Optional[EmailStr] = None
    full_name: str = Field(..., min_length=2, max_length=128)
    role: UserRole = UserRole.RESIDENTE


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, min_length=2, max_length=128)
    # role removed - role changes require admin endpoint with AdminUserUpdate
    is_active: Optional[bool] = None


class AdminUserUpdate(UserUpdate):
    """Admin-only user update schema with role field."""
    role: Optional[UserRole] = None
    password: Optional[str] = Field(None, min_length=8)
    current_password: Optional[str] = Field(None, min_length=1)


class UserResponse(UserBase):
    id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserWithToken(UserResponse):
    access_token: str
    token_type: str = "bearer"


# Patient schemas
class PatientBase(BaseModel):
    mrn: str = Field(..., min_length=1, max_length=32)
    ci: Optional[str] = Field(None, max_length=16)
    first_name: str = Field(..., min_length=1, max_length=64)
    last_name: str = Field(..., min_length=1, max_length=64)
    birth_date: Optional[datetime] = None
    sex: Optional[str] = Field(None, pattern="^[MFO]$")
    phone: Optional[str] = Field(None, max_length=32)
    address: Optional[str] = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    ci: Optional[str] = Field(None, max_length=16)
    first_name: Optional[str] = Field(None, min_length=1, max_length=64)
    last_name: Optional[str] = Field(None, min_length=1, max_length=64)
    birth_date: Optional[datetime] = None
    sex: Optional[str] = Field(None, pattern="^[MFO]$")
    phone: Optional[str] = Field(None, max_length=32)
    address: Optional[str] = None


class PatientResponse(PatientBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Template schemas
class TemplateSection(BaseModel):
    id: str
    label: str
    required: bool = False
    default_text: Optional[str] = None
    placeholder: Optional[str] = None
    order: int = 0


class TemplateBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=256)
    modality: Modality
    body_part: Optional[str] = Field(None, max_length=64)
    description: Optional[str] = None
    sections: List[TemplateSection] = []


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=256)
    modality: Optional[Modality] = None
    body_part: Optional[str] = Field(None, max_length=64)
    description: Optional[str] = None
    sections: Optional[List[TemplateSection]] = None
    is_active: Optional[bool] = None


class TemplateResponse(TemplateBase):
    id: UUID
    version: str
    is_active: bool
    is_builtin: bool = False
    created_by: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TemplateListResponse(BaseModel):
    items: List[TemplateResponse]
    total: int
    page: int
    page_size: int


# Study schemas
class StudyBase(BaseModel):
    accession_number: str = Field(..., min_length=1, max_length=32)
    patient_id: UUID
    referring_physician: Optional[str] = Field(None, max_length=128)
    modality: Modality
    study_description: Optional[str] = Field(None, max_length=256)
    body_part: Optional[str] = Field(None, max_length=64)
    study_date: Optional[datetime] = None
    study_time: Optional[str] = Field(None, max_length=16)
    priority: int = Field(default=0, ge=0, le=2)
    template_id: Optional[UUID] = None


class StudyCreate(StudyBase):
    study_instance_uid: Optional[str] = None
    reviewer_id: Optional[UUID] = None
    status: Optional[StudyStatus] = None
    report_text: Optional[str] = None
    structured_data: Optional[Dict[str, Any]] = None
    images_refs: Optional[Dict[str, Any]] = None


class StudyUpdate(BaseModel):
    referring_physician: Optional[str] = Field(None, max_length=128)
    study_description: Optional[str] = Field(None, max_length=256)
    body_part: Optional[str] = Field(None, max_length=64)
    priority: Optional[int] = Field(None, ge=0, le=2)
    template_id: Optional[UUID] = None
    reviewer_id: Optional[UUID] = None
    assignee_id: Optional[UUID] = None
    status: Optional[StudyStatus] = None
    report_text: Optional[str] = None
    structured_data: Optional[Dict[str, Any]] = None
    images_refs: Optional[Dict[str, Any]] = None
    review_notes: Optional[str] = None


class StudyAssignRequest(BaseModel):
    assignee_id: Optional[UUID] = None
    radiologist_id: Optional[UUID] = None  # compatibilidad con el cliente previo
    reason: Optional[str] = Field(None, max_length=500)


class StudyCommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=4000)


class BulkPdfRequest(BaseModel):
    study_ids: List[UUID] = Field(..., min_length=1, max_length=200)


class StudyCommentResponse(BaseModel):
    id: UUID
    study_id: UUID
    author_id: UUID
    content: str
    created_at: datetime
    author: Optional[UserResponse] = None

    class Config:
        from_attributes = True


class StudyResponse(StudyBase):
    id: UUID
    study_instance_uid: Optional[str] = None
    author_id: UUID
    reviewer_id: Optional[UUID] = None
    assignee_id: Optional[UUID] = None
    status: StudyStatus
    report_text: Optional[str] = None
    structured_data: Optional[Dict[str, Any]] = None
    images_refs: Optional[Dict[str, Any]] = None
    review_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    dictated_at: Optional[datetime] = None
    author_signed_at: Optional[datetime] = None
    reviewer_signed_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None

    # Relations (populated when needed)
    patient: Optional[PatientResponse] = None
    author: Optional[UserResponse] = None
    reviewer: Optional[UserResponse] = None
    assignee: Optional[UserResponse] = None
    template: Optional[TemplateResponse] = None

    @computed_field
    @property
    def is_author_system(self) -> bool:
        """True si el autor es el usuario técnico de sincronización (estudio aún sin autor humano)."""
        return bool(self.author and self.author.username == get_settings().sync_system_username)

    class Config:
        from_attributes = True


class StudyListResponse(BaseModel):
    items: List[StudyResponse]
    total: int
    page: int
    page_size: int


class PatientListResponse(BaseModel):
    items: List[PatientResponse]
    total: int
    page: int
    page_size: int


# HL7 schemas
class HL7MessageResponse(BaseModel):
    id: UUID
    study_id: Optional[UUID] = None
    message_type: str
    message_control_id: str
    direction: str
    status: str
    error_message: Optional[str] = None
    received_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Auth schemas
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


# Offline sync schemas
class OfflineAction(BaseModel):
    action: str
    payload: Dict[str, Any]
    timestamp: datetime


class SyncRequest(BaseModel):
    actions: List[OfflineAction]
    last_sync: Optional[datetime] = None


class SyncResponse(BaseModel):
    synced: int
    failed: int
    studies: List[StudyResponse]
    templates: List[TemplateResponse]
    patients: List[PatientResponse]


# Audit Log schemas
class AuditLogResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    entity_type: str
    entity_id: UUID
    action: str
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True