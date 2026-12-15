from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from uuid import uuid4

from sqlalchemy import (
    Column, String, Text, DateTime, ForeignKey, Enum, Index, Boolean, Integer, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class UserRole(PyEnum):
    ADMIN = "admin"
    ESPECIALISTA = "especialista"
    RESIDENTE = "residente"
    TECNICO = "tecnico"


class StudyStatus(PyEnum):
    BORRADOR = "borrador"
    DICTADO = "dictado"
    EN_REVISION = "en_revision"
    FIRMADO = "firmado"
    ENTREGADO = "entregado"


class Modality(PyEnum):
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


class SignatureRole(PyEnum):
    AUTOR = "autor"
    REVISOR = "revisor"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    username = Column(String(64), unique=True, nullable=False, index=True)
    email = Column(String(128), unique=True, nullable=True, index=True)
    full_name = Column(String(128), nullable=False)
    hashed_password = Column(String(256), nullable=False)
    role = Column(Enum(UserRole, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=UserRole.RESIDENTE, nullable=False)
    is_active = Column(Boolean, default=True)
    certificate_dn = Column(String(256), nullable=True)  # X.509 DN for digital signature
    certificate_pem = Column(Text, nullable=True)  # Full cert PEM for verification
    pkcs12_path = Column(String(256), nullable=True)  # Path to PKCS#12 file
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    studies_authored = relationship("Study", foreign_keys="Study.author_id", back_populates="author")
    studies_reviewed = relationship("Study", foreign_keys="Study.reviewer_id", back_populates="reviewer")
    signatures = relationship("DigitalSignature", back_populates="signer")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    mrn = Column(String(32), unique=True, nullable=False, index=True)  # Medical Record Number
    ci = Column(String(16), unique=True, nullable=True, index=True)  # Carné de Identidad Cuba
    first_name = Column(String(64), nullable=False)
    last_name = Column(String(64), nullable=False)
    birth_date = Column(DateTime, nullable=True)
    sex = Column(String(1), nullable=True)  # M/F
    phone = Column(String(32), nullable=True)
    address = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    studies = relationship("Study", back_populates="patient")


class Study(Base):
    __tablename__ = "studies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    accession_number = Column(String(32), unique=True, nullable=False, index=True)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)

    # Author (residente/especialista que escribe)
    author_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    # Reviewer (especialista que aprueba - opcional)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    # DICOM / HL7 fields
    study_instance_uid = Column(String(64), unique=True, nullable=True, index=True)
    referring_physician = Column(String(128), nullable=True)
    modality = Column(Enum(Modality, native_enum=False, values_callable=lambda x: [e.value for e in x]), nullable=False)
    study_description = Column(String(256), nullable=True)
    body_part = Column(String(64), nullable=True)
    study_date = Column(DateTime, nullable=True)
    study_time = Column(String(16), nullable=True)

    # Workflow
    status = Column(Enum(StudyStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=StudyStatus.BORRADOR, nullable=False, index=True)
    priority = Column(Integer, default=0)  # 0=normal, 1=urgente, 2=stat
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id"), nullable=True)

    # Content
    report_text = Column(Text, nullable=True)
    structured_data = Column(JSON, nullable=True)  # RADLEX/BI-RADS structured
    images_refs = Column(JSON, nullable=True)  # DICOM references

    # Signatures timestamps
    author_signed_at = Column(DateTime, nullable=True)
    reviewer_signed_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    dictated_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="studies")
    author = relationship("User", foreign_keys=[author_id], back_populates="studies_authored")
    reviewer = relationship("User", foreign_keys=[reviewer_id], back_populates="studies_reviewed")
    template = relationship("Template", back_populates="studies")
    signatures = relationship("DigitalSignature", back_populates="study")
    hl7_messages = relationship("HL7Message", back_populates="study")


class Template(Base):
    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(128), nullable=False)
    modality = Column(Enum(Modality, native_enum=False, values_callable=lambda x: [e.value for e in x]), nullable=False)
    body_part = Column(String(64), nullable=True)
    description = Column(Text, nullable=True)

    # Template content (structured sections)
    sections = Column(JSON, nullable=False)  # [{"id": "findings", "label": "Hallazgos", "required": true, "default_text": "..."}]

    # Metadata
    version = Column(String(16), default="1.0")
    is_active = Column(Boolean, default=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    studies = relationship("Study", back_populates="template")


class DigitalSignature(Base):
    __tablename__ = "digital_signatures"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    study_id = Column(UUID(as_uuid=True), ForeignKey("studies.id"), nullable=False)
    signer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Role: autor (quien escribe) / revisor (quien aprueba)
    role = Column(Enum(SignatureRole, native_enum=False, values_callable=lambda x: [e.value for e in x]), nullable=False, default=SignatureRole.AUTOR)

    # Signature data
    signature_value = Column(Text, nullable=False)  # Base64 encoded PKCS#7 / CMS
    certificate = Column(Text, nullable=False)  # X.509 cert PEM
    signed_hash = Column(String(128), nullable=False)  # SHA-256 of report content (hex)
    algorithm = Column(String(32), default="SHA256withRSA")

    # Timestamp Authority
    tsa_token = Column(Text, nullable=True)  # RFC 3161 TimeStampToken
    tsa_timestamp = Column(DateTime, nullable=True)

    # Status
    is_valid = Column(Boolean, default=True)
    validated_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    study = relationship("Study", back_populates="signatures")
    signer = relationship("User", back_populates="signatures")


class HL7Message(Base):
    __tablename__ = "hl7_messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    study_id = Column(UUID(as_uuid=True), ForeignKey("studies.id"), nullable=True)

    message_type = Column(String(8), nullable=False)  # ORM, ORU, MDM, ADT
    message_control_id = Column(String(64), nullable=False, index=True)
    raw_message = Column(Text, nullable=False)
    parsed_data = Column(JSON, nullable=True)

    direction = Column(String(10), nullable=False)  # inbound / outbound
    status = Column(String(20), default="received")  # received, parsed, processed, error, sent, acked
    error_message = Column(Text, nullable=True)

    received_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)

    study = relationship("Study", back_populates="hl7_messages")


class OfflineQueue(Base):
    __tablename__ = "offline_queue"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    action = Column(String(64), nullable=False)  # create_study, update_report, sign, etc.
    payload = Column(JSON, nullable=False)
    status = Column(String(20), default="pending")  # pending, synced, failed
    retry_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    synced_at = Column(DateTime, nullable=True)

    # Index for sync queries
    __table_args__ = (Index("ix_offline_queue_user_status", "user_id", "status"),)


# Audit log for immutable traceability
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    entity_type = Column(String(64), nullable=False)  # Study, Patient, Template, etc.
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    action = Column(String(64), nullable=False)  # create, update, delete, sign, view
    old_values = Column(JSON, nullable=True)
    new_values = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(256), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (Index("ix_audit_log_entity", "entity_type", "entity_id"),)