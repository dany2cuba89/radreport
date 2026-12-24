from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user
from app.database import get_db
from app.models import Patient, Study
from app.schemas import PatientResponse, StudyResponse

router = APIRouter()


@router.get("")
async def global_search(
    q: str = Query(..., min_length=2, max_length=100),
    limit: int = Query(6, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Búsqueda global de estudios y pacientes para la barra superior."""
    term = f"%{q.strip()}%"

    study_query = (
        select(Study)
        .options(
            selectinload(Study.patient),
            selectinload(Study.author),
            selectinload(Study.reviewer),
            selectinload(Study.assignee),
            selectinload(Study.template),
        )
        .where(
            or_(
                Study.accession_number.ilike(term),
                Study.study_instance_uid.ilike(term),
                Study.study_description.ilike(term),
                Study.patient.has(
                    or_(
                        Patient.first_name.ilike(term),
                        Patient.last_name.ilike(term),
                        Patient.mrn.ilike(term),
                        Patient.ci.ilike(term),
                    )
                ),
            )
        )
        .order_by(Study.created_at.desc())
        .limit(limit)
    )
    studies_result = await db.execute(study_query)
    studies = [StudyResponse.model_validate(s) for s in studies_result.scalars().all()]

    patient_query = (
        select(Patient)
        .where(
            or_(
                Patient.first_name.ilike(term),
                Patient.last_name.ilike(term),
                Patient.mrn.ilike(term),
                Patient.ci.ilike(term),
                Patient.phone.ilike(term),
            )
        )
        .order_by(Patient.last_name.asc())
        .limit(limit)
    )
    patients_result = await db.execute(patient_query)
    patients = [PatientResponse.model_validate(p) for p in patients_result.scalars().all()]

    return {"studies": studies, "patients": patients}
