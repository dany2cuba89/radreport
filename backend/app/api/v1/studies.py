from typing import List, Optional
from uuid import UUID
from datetime import datetime
import hashlib

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user, require_role
from app.database import get_db
from app.models import Study, StudyStatus, Modality, User, UserRole, DigitalSignature, SignatureRole
from app.schemas import StudyCreate, StudyUpdate, StudyResponse, StudyListResponse
from app.services.pdf import generate_study_pdf

router = APIRouter()


@router.get("", response_model=StudyListResponse)
async def list_studies(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[StudyStatus] = Query(None),
    modality: Optional[Modality] = Query(None),
    patient_id: Optional[UUID] = Query(None),
    author_id: Optional[UUID] = Query(None),
    reviewer_id: Optional[UUID] = Query(None),
    search: Optional[str] = Query(None, description="Buscar por accession_number, study_instance_uid, descripción"),
    my_studies: bool = Query(False, description="Solo mis estudios (como autor)"),
    date_from: Optional[datetime] = Query(None, description="Fecha desde (ISO 8601)"),
    date_to: Optional[datetime] = Query(None, description="Fecha hasta (ISO 8601)"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    )

    if status:
        query = query.where(Study.status == status)
    if modality:
        query = query.where(Study.modality == modality)
    if patient_id:
        query = query.where(Study.patient_id == patient_id)
    if author_id:
        query = query.where(Study.author_id == author_id)
    if reviewer_id:
        query = query.where(Study.reviewer_id == reviewer_id)
    if my_studies:
        query = query.where(Study.author_id == current_user.id)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Study.accession_number.ilike(search_term),
                Study.study_instance_uid.ilike(search_term),
                Study.study_description.ilike(search_term),
            )
        )

    if date_from:
        query = query.where(Study.study_date >= date_from)
    if date_to:
        query = query.where(Study.study_date <= date_to)

    # Total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.order_by(desc(Study.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    studies = result.scalars().all()

    return StudyListResponse(
        items=[StudyResponse.model_validate(s) for s in studies],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/{study_id}", response_model=StudyResponse)
async def get_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")
    return StudyResponse.model_validate(study)


@router.post("", response_model=StudyResponse, status_code=status.HTTP_201_CREATED)
async def create_study(
    study_data: StudyCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # Check accession_number unique
    result = await db.execute(select(Study).where(Study.accession_number == study_data.accession_number))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="El número de acceso ya existe")

    if study_data.study_instance_uid:
        result = await db.execute(select(Study).where(Study.study_instance_uid == study_data.study_instance_uid))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="El Study Instance UID ya existe")

    # Create study with current user as author
    study_dict = study_data.model_dump()
    study_dict["author_id"] = current_user.id
    study_dict["status"] = StudyStatus.BORRADOR
    
    study = Study(**study_dict)
    db.add(study)
    await db.commit()
    await db.refresh(study)

    # Reload with relationships
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == study.id)
    result = await db.execute(query)
    study = result.scalar_one()
    return StudyResponse.model_validate(study)


@router.patch("/{study_id}", response_model=StudyResponse)
async def update_study(
    study_id: UUID,
    study_data: StudyUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    # Permission check: only author, reviewer, or admin can modify
    is_author = study.author_id == current_user.id
    is_reviewer = study.reviewer_id == current_user.id
    is_admin = current_user.role == UserRole.ADMIN
    
    if not (is_author or is_reviewer or is_admin):
        raise HTTPException(status_code=403, detail="No tiene permiso para modificar este estudio")

    update_data = study_data.model_dump(exclude_unset=True)

    # Handle status transitions
    if "status" in update_data:
        new_status = update_data["status"]
        old_status = study.status
        
        # Valid transitions:
        # BORRADOR -> DICTADO (author signs)
        # DICTADO -> EN_REVISION (request review)
        # EN_REVISION -> FIRMADO (reviewer approves and signs)
        # EN_REVISION -> DICTADO (reviewer returns with observations)
        # FIRMADO -> ENTREGADO (system/PDF generation)
        
        if new_status.value == StudyStatus.DICTADO.value and old_status.value == StudyStatus.BORRADOR.value:
            # Author finishes dictation and signs authorship
            if not is_author and not is_admin:
                raise HTTPException(status_code=403, detail="Solo el autor puede dictar el estudio")
            study.dictated_at = datetime.utcnow()
            study.author_signed_at = datetime.utcnow()
            
            # Create author digital signature record
            if study.report_text:
                report_hash = hashlib.sha256(study.report_text.encode()).hexdigest()
                author_signature = DigitalSignature(
                    study_id=study.id,
                    signer_id=current_user.id,
                    role=SignatureRole.AUTOR,
                    signature_value="AUTO_AUTHOR_SIGNATURE_PLACEHOLDER",  # Placeholder - real PKCS#7 requires client-side signing
                    certificate=current_user.certificate_pem or "NO_CERTIFICATE",
                    signed_hash=report_hash,
                    algorithm="SHA256withRSA",
                )
                db.add(author_signature)

        elif new_status.value == StudyStatus.EN_REVISION.value and old_status.value == StudyStatus.DICTADO.value:
            # Request review (author or system)
            if not is_author and not is_admin:
                raise HTTPException(status_code=403, detail="Solo el autor puede solicitar revisión")
               
        elif new_status.value == StudyStatus.FIRMADO.value and old_status.value == StudyStatus.EN_REVISION.value:
            # Reviewer approves and signs validation
            if not (is_reviewer or is_admin) and current_user.role != UserRole.ESPECIALISTA:
                raise HTTPException(status_code=403, detail="Solo un especialista puede aprobar y firmar")
            study.reviewer_id = current_user.id
            study.reviewer_signed_at = datetime.utcnow()
            
            # Create reviewer digital signature record
            if study.report_text:
                report_hash = hashlib.sha256(study.report_text.encode()).hexdigest()
                reviewer_signature = DigitalSignature(
                    study_id=study.id,
                    signer_id=current_user.id,
                    role=SignatureRole.REVISOR,
                    signature_value="AUTO_REVIEWER_SIGNATURE_PLACEHOLDER",  # Placeholder - real PKCS#7 requires client-side signing
                    certificate=current_user.certificate_pem or "NO_CERTIFICATE",
                    signed_hash=report_hash,
                    algorithm="SHA256withRSA",
                )
                db.add(reviewer_signature)

        elif new_status.value == StudyStatus.DICTADO.value and old_status.value == StudyStatus.EN_REVISION.value:
            # Reviewer returns to author with observations
            if not (is_reviewer or is_admin) and current_user.role != UserRole.ESPECIALISTA:
                raise HTTPException(status_code=403, detail="Solo un especialista puede devolver a borrador")
            study.reviewer_id = None
           
        elif new_status.value == StudyStatus.ENTREGADO.value and old_status.value == StudyStatus.FIRMADO.value:
            # Delivered (system)
            study.delivered_at = datetime.utcnow()
            
        elif new_status.value == StudyStatus.BORRADOR.value and old_status.value in [StudyStatus.DICTADO.value, StudyStatus.EN_REVISION.value]:
            # Admin can force back to borrador
            if not is_admin:
                raise HTTPException(status_code=403, detail="Solo admin puede forzar a borrador")
            study.reviewer_id = None
            study.author_signed_at = None
            study.reviewer_signed_at = None
            
            # Delete associated digital signatures
            from sqlalchemy import delete
            await db.execute(delete(DigitalSignature).where(DigitalSignature.study_id == study.id))
        
        else:
            # Check if it's a valid transition
            valid_transitions = {
                StudyStatus.BORRADOR.value: [StudyStatus.DICTADO.value],
                StudyStatus.DICTADO.value: [StudyStatus.EN_REVISION.value, StudyStatus.BORRADOR.value],
                StudyStatus.EN_REVISION.value: [StudyStatus.FIRMADO.value, StudyStatus.DICTADO.value],
                StudyStatus.FIRMADO.value: [StudyStatus.ENTREGADO.value],
            }
            if old_status.value not in valid_transitions or new_status.value not in valid_transitions[old_status.value]:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Transición de estado inválida: {old_status.value} -> {new_status.value}"
                )

    for field, value in update_data.items():
        setattr(study, field, value)

    await db.commit()
    await db.refresh(study)
    return StudyResponse.model_validate(study)


@router.post("/{study_id}/request-review", response_model=StudyResponse)
async def request_review(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Author requests review by a specialist"""
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    # Only author or admin can request review
    if study.author_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Solo el autor puede solicitar revisión")

    if study.status != StudyStatus.DICTADO:
        raise HTTPException(status_code=400, detail="El estudio debe estar en estado 'dictado' para solicitar revisión")

    study.status = StudyStatus.EN_REVISION
    await db.commit()
    await db.refresh(study)
    return StudyResponse.model_validate(study)


@router.post("/{study_id}/approve", response_model=StudyResponse)
async def approve_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Specialist approves and signs the study (dual signature)"""
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    # Only specialist or admin can approve
    if current_user.role not in [UserRole.ESPECIALISTA, UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Solo un especialista puede aprobar el estudio")

    if study.status != StudyStatus.EN_REVISION:
        raise HTTPException(status_code=400, detail="El estudio debe estar en revisión para ser aprobado")

    study.status = StudyStatus.FIRMADO
    study.reviewer_id = current_user.id
    study.reviewer_signed_at = datetime.utcnow()
    
    # Create reviewer digital signature record
    if study.report_text:
        report_hash = hashlib.sha256(study.report_text.encode()).hexdigest()
        reviewer_signature = DigitalSignature(
            study_id=study.id,
            signer_id=current_user.id,
            role=SignatureRole.REVISOR,
            signature_value="AUTO_REVIEWER_SIGNATURE_PLACEHOLDER",
            certificate=current_user.certificate_pem or "NO_CERTIFICATE",
            signed_hash=report_hash,
            algorithm="SHA256withRSA",
        )
        db.add(reviewer_signature)

    await db.commit()
    await db.refresh(study)
    return StudyResponse.model_validate(study)


@router.post("/{study_id}/return", response_model=StudyResponse)
async def return_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Specialist returns study to author with observations"""
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    # Only specialist or admin can return
    if current_user.role not in [UserRole.ESPECIALISTA, UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Solo un especialista puede devolver el estudio")

    if study.status != StudyStatus.EN_REVISION:
        raise HTTPException(status_code=400, detail="El estudio debe estar en revisión para ser devuelto")

    study.status = StudyStatus.DICTADO
    study.reviewer_id = None
    study.reviewer_signed_at = None
    await db.commit()
    await db.refresh(study)
    return StudyResponse.model_validate(study)


@router.delete("/{study_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN))
):
    result = await db.execute(select(Study).where(Study.id == study_id))
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    await db.delete(study)
    await db.commit()


@router.get("/{study_id}/pdf")
async def download_study_pdf(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Generate and return PDF for a study - can be printed from browser"""
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")
    
    pdf_bytes = await generate_study_pdf(study)
    
    from fastapi.responses import Response
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="informe-{study.accession_number}.pdf"'
        }
    )