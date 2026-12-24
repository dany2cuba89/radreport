from typing import List, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, field_validator

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user
from app.database import get_db
from app.models import Study, Template, Patient, OfflineQueue, User, UserRole, StudyStatus, Modality
from app.schemas import SyncRequest, SyncResponse, StudyResponse, TemplateResponse, PatientResponse
from app.services.template_catalog import list_builtin_templates

router = APIRouter()


# Pydantic models for type coercion in sync actions
class SyncStudyCreate(BaseModel):
    accession_number: str
    patient_id: UUID
    study_instance_uid: Optional[str] = None
    modality: str
    study_description: Optional[str] = None
    referring_physician: Optional[str] = None
    study_date: Optional[str] = None
    study_time: Optional[str] = None
    body_part: Optional[str] = None
    priority: int = 0
    template_id: Optional[UUID] = None
    author_id: Optional[UUID] = None

    @field_validator('study_date', mode='before')
    @classmethod
    def parse_study_date(cls, v):
        if v is None or v == '':
            return None
        if isinstance(v, str):
            # Try multiple formats
            for fmt in ('%Y-%m-%d', '%Y%m%d', '%d/%m/%Y'):
                try:
                    return datetime.strptime(v, fmt).date()
                except ValueError:
                    continue
            raise ValueError(f"Invalid date format: {v}")
        return v


class SyncPatientCreate(BaseModel):
    mrn: str
    first_name: str
    last_name: str
    birth_date: Optional[str] = None
    sex: str = 'O'
    ci: Optional[str] = None

    @field_validator('birth_date', mode='before')
    @classmethod
    def parse_birth_date(cls, v):
        if v is None or v == '':
            return None
        if isinstance(v, str):
            for fmt in ('%Y-%m-%d', '%Y%m%d', '%d/%m/%Y'):
                try:
                    return datetime.strptime(v, fmt).date()
                except ValueError:
                    continue
            raise ValueError(f"Invalid date format: {v}")
        return v


class SyncTemplateCreate(BaseModel):
    name: str
    modality: Modality
    body_part: Optional[str] = None
    description: Optional[str] = None
    sections: List[dict] = []


@router.post("", response_model=SyncResponse)
async def sync_offline_data(
    sync_request: SyncRequest,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Sync offline actions from client (PWA offline-first)"""
    synced = 0
    failed = 0
    synced_studies = []
    synced_templates = []
    synced_patients = []

    for action in sync_request.actions:
        try:
            if action.action == "create_study":
                study_data = action.payload
                # Validate and coerce types
                study_validated = SyncStudyCreate(**study_data)
                study_dict = study_validated.model_dump()
                # Convert date strings to date objects
                if study_dict.get('study_date') and isinstance(study_dict['study_date'], str):
                    study_dict['study_date'] = study_validated.study_date
                study = Study(**study_dict)
                db.add(study)
                await db.flush()
                synced_studies.append(study)

            elif action.action == "update_study":
                study_id = action.payload.get("id")
                result = await db.execute(select(Study).where(Study.id == study_id))
                study = result.scalar_one_or_none()
                if study:
                    for k, v in action.payload.items():
                        if k != "id":
                            setattr(study, k, v)
                    synced_studies.append(study)

            elif action.action == "create_patient":
                patient_data = action.payload
                # Validate and coerce types
                patient_validated = SyncPatientCreate(**patient_data)
                patient_dict = patient_validated.model_dump()
                if patient_dict.get('birth_date') and isinstance(patient_dict['birth_date'], str):
                    patient_dict['birth_date'] = patient_validated.birth_date
                patient = Patient(**patient_dict)
                db.add(patient)
                await db.flush()
                synced_patients.append(patient)

            elif action.action == "update_patient":
                patient_id = action.payload.get("id")
                result = await db.execute(select(Patient).where(Patient.id == patient_id))
                patient = result.scalar_one_or_none()
                if patient:
                    for k, v in action.payload.items():
                        if k != "id":
                            setattr(patient, k, v)
                    synced_patients.append(patient)

            elif action.action == "create_template":
                if current_user.role not in (UserRole.ESPECIALISTA, UserRole.ADMIN):
                    raise HTTPException(status_code=403, detail="Solo especialistas y administradores pueden crear plantillas")
                template_validated = SyncTemplateCreate(**action.payload)
                template = Template(
                    **template_validated.model_dump(),
                    created_by=current_user.id,
                )
                db.add(template)
                await db.flush()
                synced_templates.append(template)

            else:
                failed += 1
                continue

            # Log to offline queue as synced
            queue_entry = OfflineQueue(
                user_id=current_user.id,
                action=action.action,
                payload=action.payload,
                status="synced",
                synced_at=datetime.utcnow(),
            )
            db.add(queue_entry)
            synced += 1

        except Exception as e:
            failed += 1
            # Log failed action
            queue_entry = OfflineQueue(
                user_id=current_user.id,
                action=action.action,
                payload=action.payload,
                status="failed",
                retry_count=1,
                error_message=str(e),
            )
            db.add(queue_entry)

    await db.commit()

    # Return current server state for client to reconcile
    studies_q = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author)
    ).where(Study.author_id == current_user.id).limit(100)
    templates_q = select(Template).where(Template.is_active.is_(True), Template.created_by.is_not(None)).limit(1000)
    patients_q = select(Patient).limit(200)

    if sync_request.last_sync:
        studies_q = studies_q.where(Study.updated_at > sync_request.last_sync)
        templates_q = templates_q.where(Template.updated_at > sync_request.last_sync)
        patients_q = patients_q.where(Patient.updated_at > sync_request.last_sync)

    studies_result = await db.execute(studies_q)
    templates_result = await db.execute(templates_q)
    patients_result = await db.execute(patients_q)

    return SyncResponse(
        synced=synced,
        failed=failed,
        studies=[StudyResponse.model_validate(s) for s in studies_result.scalars().all()],
        templates=[
            *[
                TemplateResponse.model_validate(item)
                for item in list_builtin_templates()
                if item["is_active"]
            ],
            *[
                TemplateResponse.model_validate(item)
                for item in templates_result.scalars().all()
            ],
        ],
        patients=[PatientResponse.model_validate(p) for p in patients_result.scalars().all()],
    )


@router.get("/pending", response_model=List[dict])
async def get_pending_sync(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get pending offline actions for current user"""
    result = await db.execute(
        select(OfflineQueue)
        .where(OfflineQueue.user_id == current_user.id, OfflineQueue.status == "pending")
        .order_by(OfflineQueue.created_at)
    )
    pending = result.scalars().all()
    return [
        {
            "id": str(p.id),
            "action": p.action,
            "payload": p.payload,
            "created_at": p.created_at.isoformat(),
        }
        for p in pending
    ]


@router.post("/retry/{queue_id}")
async def retry_sync_action(
    queue_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Retry a failed sync action"""
    result = await db.execute(
        select(OfflineQueue).where(OfflineQueue.id == queue_id, OfflineQueue.user_id == current_user.id)
    )
    queue_entry = result.scalar_one_or_none()
    if not queue_entry:
        raise HTTPException(status_code=404, detail="Acción no encontrada")

    queue_entry.status = "pending"
    queue_entry.retry_count += 1
    queue_entry.error_message = None
    await db.commit()

    return {"message": "Acción encolada para reintento"}