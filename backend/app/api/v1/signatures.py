from typing import List, Optional
from uuid import UUID
from datetime import datetime
import hashlib

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user, require_role
from app.database import get_db
from app.models import Study, StudyStatus, DigitalSignature, User
from app.schemas import SignatureCreate, SignatureResponse

router = APIRouter()


@router.post("", response_model=SignatureResponse, status_code=status.HTTP_201_CREATED)
async def create_signature(
    signature_data: SignatureCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # Verify study exists and is in DICTATED status
    result = await db.execute(
        select(Study).options(selectinload(Study.signatures)).where(Study.id == signature_data.study_id)
    )
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    if study.status != StudyStatus.DICTATED:
        raise HTTPException(status_code=400, detail="El estudio debe estar en estado DICTATED para firmar")

    # Verify the hash matches the current report content
    if study.report_text:
        current_hash = hashlib.sha256(study.report_text.encode()).hexdigest()
        if current_hash != signature_data.signed_hash:
            raise HTTPException(status_code=400, detail="El hash del reporte no coincide (el reporte fue modificado)")

    # Check if already signed by this user
    existing = [s for s in study.signatures if s.signer_id == current_user.id]
    if existing:
        raise HTTPException(status_code=400, detail="Ya ha firmado este estudio")

    # Create signature
    signature = DigitalSignature(
        study_id=signature_data.study_id,
        signer_id=current_user.id,
        signature_value=signature_data.signature_value,
        certificate=signature_data.certificate,
        signed_hash=signature_data.signed_hash,
        algorithm="SHA256withRSA",
    )
    db.add(signature)

    # Update study status
    study.status = StudyStatus.SIGNED
    study.signed_at = datetime.utcnow()

    await db.commit()
    await db.refresh(signature)

    return SignatureResponse.model_validate(signature)


@router.get("/study/{study_id}", response_model=List[SignatureResponse])
async def get_study_signatures(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    result = await db.execute(
        select(DigitalSignature)
        .options(selectinload(DigitalSignature.signer))
        .where(DigitalSignature.study_id == study_id)
    )
    signatures = result.scalars().all()
    return [SignatureResponse.model_validate(s) for s in signatures]


@router.get("/{signature_id}", response_model=SignatureResponse)
async def get_signature(
    signature_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    result = await db.execute(
        select(DigitalSignature).options(selectinload(DigitalSignature.signer)).where(DigitalSignature.id == signature_id)
    )
    signature = result.scalar_one_or_none()
    if not signature:
        raise HTTPException(status_code=404, detail="Firma no encontrada")
    return SignatureResponse.model_validate(signature)