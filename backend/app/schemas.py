from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum
from pydantic import BaseModel, Field, EmailStr


# Enums (matching DB)
class UserRole(str, Enum):
    ADMIN = "admin"
    ESPECIALISTA = "especialista"
    RESIDENTE = "residente"
    TECNICO = "tecnico"


class StudyStatus(str, Enum):
    BORRADOR = "borrador"
    DICTADO = "dictado"
    EN_REVISION = "en_revision"
    FIRMADO = "firmado"
    ENTREGADO = "entregado"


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


class SignatureRole(str, Enum):
    AUTOR = "autor"
    REVISOR = "revisor"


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
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    certificate_dn: Optional[str] = None
    certificate_pem: Optional[str] = None
    pkcs12_path: Optional[str] = None


class UserResponse(UserBase):
    id: UUID
    is_active: bool
    certificate_dn: Optional[str] = None
    certificate_pem: Optional[str] = None
    pkcs12_path: Optional[str] = None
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
    sex: Optional[str] = Field(None, pattern="^[MF]$")
    phone: Optional[str] = Field(None, max_length=32)
    address: Optional[str] = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    ci: Optional[str] = Field(None, max_length=16)
    first_name: Optional[str] = Field(None, min_length=1, max_length=64)
    last_name: Optional[str] = Field(None, min_length=1, max_length=64)
    birth_date: Optional[datetime] = None
    sex: Optional[str] = Field(None, pattern="^[MF]$")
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
    name: str = Field(..., min_length=1, max_length=128)
    modality: Modality
    body_part: Optional[str] = Field(None, max_length=64)
    description: Optional[str] = None
    sections: List[TemplateSection] = []


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128)
    modality: Optional[Modality] = None
    body_part: Optional[str] = Field(None, max_length=64)
    description: Optional[str] = None
    sections: Optional[List[TemplateSection]] = None
    is_active: Optional[bool] = None


class TemplateResponse(TemplateBase):
    id: UUID
    version: str
    is_active: bool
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


class StudyUpdate(BaseModel):
    referring_physician: Optional[str] = Field(None, max_length=128)
    study_description: Optional[str] = Field(None, max_length=256)
    body_part: Optional[str] = Field(None, max_length=64)
    priority: Optional[int] = Field(None, ge=0, le=2)
    template_id: Optional[UUID] = None
    status: Optional[StudyStatus] = None
    report_text: Optional[str] = None
    structured_data: Optional[Dict[str, Any]] = None
    images_refs: Optional[Dict[str, Any]] = None


class StudyResponse(StudyBase):
    id: UUID
    study_instance_uid: Optional[str] = None
    author_id: UUID
    reviewer_id: Optional[UUID] = None
    status: StudyStatus
    report_text: Optional[str] = None
    structured_data: Optional[Dict[str, Any]] = None
    images_refs: Optional[Dict[str, Any]] = None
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
    template: Optional[TemplateResponse] = None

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


# Digital Signature schemas
class SignatureCreate(BaseModel):
    study_id: UUID
    role: SignatureRole = SignatureRole.AUTOR
    signature_value: str  # Base64 PKCS#7
    certificate: str  # PEM
    signed_hash: str  # SHA-256 hex


class SignatureResponse(BaseModel):
    id: UUID
    study_id: UUID
    signer_id: UUID
    role: SignatureRole
    algorithm: str
    tsa_timestamp: Optional[datetime] = None
    is_valid: bool
    validated_at: Optional[datetime] = None
    created_at: datetime
    signer: Optional[UserResponse] = None

    class Config:
        from_attributes = True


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
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


# Speech-to-Text schemas
class STTRequest(BaseModel):
    audio_base64: str
    language: str = "es"


class STTResponse(BaseModel):
    text: str
    confidence: float
    language: str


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