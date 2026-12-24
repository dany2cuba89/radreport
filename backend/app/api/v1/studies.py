from typing import List, Optional
from uuid import UUID
from datetime import datetime, date, timedelta
import hashlib
import io
import zipfile

from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from sqlalchemy import select, func, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user, require_role
from app.config import get_settings
from app.database import get_db
from app.models import Study, StudyStatus, Modality, User, UserRole, Patient, SystemConfig, StudyComment, AuditLog, Template
from app.schemas import (
    StudyCreate, StudyUpdate, StudyResponse, StudyListResponse,
    StudyAssignRequest, StudyCommentCreate, StudyCommentResponse, BulkPdfRequest,
)
from app.services.pdf import generate_study_pdf
from app.services import log_study_action
from app.utils import generate_accession_number
from app.api.v1.notifications import send_notification
from app.services.template_catalog import get_builtin_template

router = APIRouter()


def _study_query(study_id=None):
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.assignee),
    )
    if study_id is not None:
        query = query.where(Study.id == study_id)
    return query


async def _reload_study(db: AsyncSession, study_id) -> Study:
    result = await db.execute(_study_query(study_id).execution_options(populate_existing=True))
    return result.scalar_one()


def _is_system_authored(study: Study) -> bool:
    """True si el estudio sigue teniendo como autor al usuario técnico de sincronización."""
    return bool(study.author and study.author.username == get_settings().sync_system_username)


def _to_model_status(value) -> StudyStatus:
    if value is None:
        return None
    return StudyStatus(getattr(value, "value", value))


def _can_view_study(study: Study, user: User) -> bool:
    if user.role == UserRole.ADMIN:
        return True
    if study.author_id == user.id or study.reviewer_id == user.id or study.assignee_id == user.id:
        return True
    if user.role == UserRole.ESPECIALISTA:
        return True
    if user.role in (UserRole.RESIDENTE, UserRole.TECNICO):
        return study.status == StudyStatus.RECIBIDO
    return False


def _can_edit_content(study: Study, user: User) -> bool:
    """Permiso para editar el contenido del estudio según su estado actual."""
    is_admin = user.role == UserRole.ADMIN
    is_specialist = user.role == UserRole.ESPECIALISTA
    is_resident_or_tecnico = user.role in (UserRole.RESIDENTE, UserRole.TECNICO)
    is_author = study.author_id == user.id

    if study.status == StudyStatus.APROBADO:
        return False
    if study.status == StudyStatus.REVISADO:
        return is_specialist or is_admin
    # RECIBIDO: autor, admin, o cualquier usuario clínico si aún tiene autor técnico
    return is_admin or is_author or (_is_system_authored(study) and (is_resident_or_tecnico or is_specialist))


@router.get("", response_model=StudyListResponse)
async def list_studies(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[StudyStatus] = Query(None),
    modality: Optional[Modality] = Query(None),
    patient_id: Optional[UUID] = Query(None),
    author_id: Optional[UUID] = Query(None),
    reviewer_id: Optional[UUID] = Query(None),
    assignee_id: Optional[UUID] = Query(None),
    search: Optional[str] = Query(None, description="Buscar por accession_number, study_instance_uid, descripción"),
    my_studies: bool = Query(False, description="Solo mis estudios (como autor)"),
    my_assigned: bool = Query(False, description="Solo mis estudios asignados"),
    pending_my_review: bool = Query(False, description="Estudios pendientes de aprobación (para el especialista o propios del autor)"),
    date_from: Optional[date] = Query(None, description="Fecha desde (ISO 8601)"),
    date_to: Optional[date] = Query(None, description="Fecha hasta (ISO 8601)"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = _study_query()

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
    if assignee_id:
        query = query.where(Study.assignee_id == assignee_id)
    if my_studies:
        query = query.where(Study.author_id == current_user.id)
    if my_assigned:
        query = query.where(Study.assignee_id == current_user.id)
    if pending_my_review:
        # Estudios REVISADOS pendientes de aprobación
        query = query.where(Study.status == StudyStatus.REVISADO)
        if current_user.role in (UserRole.ESPECIALISTA, UserRole.ADMIN):
            if current_user.role != UserRole.ADMIN:
                query = query.where(or_(Study.reviewer_id == current_user.id, Study.reviewer_id.is_(None)))
        else:
            # Residentes/técnicos ven sus propios estudios esperando aprobación
            query = query.where(Study.author_id == current_user.id)
    if search:
        search_term = f"%{search}%"
        query = query.join(Study.patient).where(
            or_(
                Study.accession_number.ilike(search_term),
                Study.study_instance_uid.ilike(search_term),
                Study.study_description.ilike(search_term),
                Study.patient.has(
                    or_(
                        Patient.first_name.ilike(search_term),
                        Patient.last_name.ilike(search_term),
                        Patient.mrn.ilike(search_term),
                        Patient.ci.ilike(search_term),
                    )
                ),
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


@router.get("/dashboard")
async def get_studies_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Resumen real y agregado para la pantalla de inicio."""
    now = datetime.utcnow()
    today_start = datetime.combine(now.date(), datetime.min.time())
    week_start = today_start - timedelta(days=6)

    status_rows = (await db.execute(
        select(Study.status, func.count(Study.id)).group_by(Study.status)
    )).all()
    by_status = {"recibido": 0, "revisado": 0, "aprobado": 0}
    for status_value, count in status_rows:
        key = status_value.value if hasattr(status_value, "value") else str(status_value)
        by_status[key] = int(count)
    total = sum(by_status.values())

    today_count = await db.scalar(
        select(func.count(Study.id)).where(Study.created_at >= today_start)
    ) or 0
    week_count = await db.scalar(
        select(func.count(Study.id)).where(Study.created_at >= week_start)
    ) or 0
    approved_today = await db.scalar(
        select(func.count(Study.id)).where(Study.reviewer_signed_at >= today_start)
    ) or 0
    urgent_open = await db.scalar(
        select(func.count(Study.id)).where(
            Study.priority >= 1,
            Study.status != StudyStatus.APROBADO,
        )
    ) or 0

    my_studies = await db.scalar(
        select(func.count(Study.id)).where(Study.author_id == current_user.id)
    ) or 0
    my_assigned = await db.scalar(
        select(func.count(Study.id)).where(Study.assignee_id == current_user.id)
    ) or 0

    pending_query = select(func.count(Study.id)).where(Study.status == StudyStatus.REVISADO)
    if current_user.role in (UserRole.ESPECIALISTA, UserRole.ADMIN):
        if current_user.role != UserRole.ADMIN:
            pending_query = pending_query.where(
                or_(Study.reviewer_id == current_user.id, Study.reviewer_id.is_(None))
            )
    else:
        pending_query = pending_query.where(Study.author_id == current_user.id)
    pending_my_review = await db.scalar(pending_query) or 0

    modality_rows = (await db.execute(
        select(Study.modality, func.count(Study.id))
        .group_by(Study.modality)
        .order_by(func.count(Study.id).desc())
    )).all()
    by_modality = [
        {
            "modality": m.value if hasattr(m, "value") else str(m),
            "count": int(count),
        }
        for m, count in modality_rows
    ]

    recent_result = await db.execute(
        _study_query().order_by(desc(Study.created_at)).limit(8)
    )
    recent_studies = [StudyResponse.model_validate(s) for s in recent_result.scalars().all()]

    return {
        "total": total,
        "by_status": by_status,
        "today": int(today_count),
        "this_week": int(week_count),
        "approved_today": int(approved_today),
        "urgent_open": int(urgent_open),
        "my_studies": int(my_studies),
        "my_assigned": int(my_assigned),
        "pending_my_review": int(pending_my_review),
        "by_modality": by_modality,
        "recent": recent_studies,
    }


@router.get("/analytics")
async def get_studies_analytics(
    date_from: Optional[date] = Query(None, description="Fecha desde (ISO 8601)"),
    date_to: Optional[date] = Query(None, description="Fecha hasta (ISO 8601)"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Estadísticas agregadas de estudios en un rango de fechas."""
    today = datetime.utcnow().date()
    start_date = date_from or (today - timedelta(days=29))
    end_date = date_to or today
    if end_date < start_date:
        raise HTTPException(status_code=400, detail="La fecha final no puede ser anterior a la inicial")
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date + timedelta(days=1), datetime.min.time())

    in_range = (Study.created_at >= start_dt, Study.created_at < end_dt)

    status_rows = (await db.execute(
        select(Study.status, func.count(Study.id)).where(*in_range).group_by(Study.status)
    )).all()
    by_status = {"recibido": 0, "revisado": 0, "aprobado": 0}
    for status_value, count in status_rows:
        key = status_value.value if hasattr(status_value, "value") else str(status_value)
        by_status[key] = int(count)
    total = sum(by_status.values())

    modality_rows = (await db.execute(
        select(Study.modality, func.count(Study.id)).where(*in_range).group_by(Study.modality)
        .order_by(func.count(Study.id).desc())
    )).all()
    by_modality = [
        {"modality": m.value if hasattr(m, "value") else str(m), "count": int(c)}
        for m, c in modality_rows
    ]

    day_rows = (await db.execute(
        select(func.date(Study.created_at), func.count(Study.id)).where(*in_range)
        .group_by(func.date(Study.created_at)).order_by(func.date(Study.created_at))
    )).all()
    approved_day_rows = (await db.execute(
        select(func.date(Study.reviewer_signed_at), func.count(Study.id))
        .where(Study.reviewer_signed_at >= start_dt, Study.reviewer_signed_at < end_dt,
               Study.status == StudyStatus.APROBADO)
        .group_by(func.date(Study.reviewer_signed_at)).order_by(func.date(Study.reviewer_signed_at))
    )).all()
    created_by_day = {str(d): int(c) for d, c in day_rows if d}
    approved_by_day = {str(d): int(c) for d, c in approved_day_rows if d}
    days = sorted(set(created_by_day) | set(approved_by_day))
    by_day = [
        {"date": d, "created": created_by_day.get(d, 0), "approved": approved_by_day.get(d, 0)}
        for d in days
    ]

    approved_rows = (await db.execute(
        select(Study.reviewer_id, User.full_name, Study.created_at, Study.author_signed_at, Study.reviewer_signed_at)
        .join(User, User.id == Study.reviewer_id, isouter=True)
        .where(Study.reviewer_signed_at >= start_dt, Study.reviewer_signed_at < end_dt,
               Study.status == StudyStatus.APROBADO)
    )).all()
    tat_hours = []
    specialists: dict = {}
    for reviewer_id, full_name, created_at, author_signed_at, reviewer_signed_at in approved_rows:
        base = author_signed_at or created_at
        hours = max((reviewer_signed_at - base).total_seconds() / 3600.0, 0.0) if base and reviewer_signed_at else None
        if hours is not None:
            tat_hours.append(hours)
        key = str(reviewer_id) if reviewer_id else "unknown"
        entry = specialists.setdefault(key, {"user_id": key, "name": full_name or "Sin asignar", "approved": 0, "_tat": []})
        entry["approved"] += 1
        if hours is not None:
            entry["_tat"].append(hours)
    by_specialist = []
    for entry in sorted(specialists.values(), key=lambda e: e["approved"], reverse=True):
        tat = entry.pop("_tat")
        entry["avg_tat_hours"] = round(sum(tat) / len(tat), 2) if tat else None
        by_specialist.append(entry)

    # Devoluciones (revisado -> recibido) registradas en auditoría dentro del rango
    logs = (await db.execute(
        select(AuditLog.old_values, AuditLog.new_values).where(
            AuditLog.entity_type == "Study",
            AuditLog.action == "update",
            AuditLog.created_at >= start_dt,
            AuditLog.created_at < end_dt,
        )
    )).all()
    returned_count = 0
    for old_values, new_values in logs:
        try:
            if (old_values or {}).get("status") == "revisado" and (new_values or {}).get("status") == "recibido":
                returned_count += 1
        except Exception:
            continue

    approved_total = len(approved_rows)
    return {
        "date_from": start_date.isoformat(),
        "date_to": end_date.isoformat(),
        "total": total,
        "by_status": by_status,
        "by_modality": by_modality,
        "by_day": by_day,
        "by_specialist": by_specialist,
        "approved": approved_total,
        "returned": returned_count,
        "avg_tat_hours": round(sum(tat_hours) / len(tat_hours), 2) if tat_hours else None,
        "approval_rate": round((by_status["aprobado"] / total * 100.0), 1) if total else 0.0,
    }


@router.post("/bulk-pdf")
async def bulk_download_pdfs(
    payload: BulkPdfRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Empaqueta en un ZIP los PDFs de varios estudios aprobados."""
    from fastapi.responses import Response

    ids = list(dict.fromkeys(payload.study_ids))
    result = await db.execute(_study_query().where(Study.id.in_(ids)))
    found = {s.id: s for s in result.scalars().all()}

    hospital_result = await db.execute(
        select(SystemConfig).where(SystemConfig.key == "general.hospital_name")
    )
    hospital_config = hospital_result.scalar_one_or_none()
    hospital_name = (hospital_config.value if hospital_config and hospital_config.value else None) or "Hospital"

    buffer = io.BytesIO()
    included = 0
    skipped = []
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for study_id in ids:
            study = found.get(study_id)
            if not study or not _can_view_study(study, current_user) or study.status != StudyStatus.APROBADO:
                skipped.append(str(study_id))
                continue
            pdf_bytes = generate_study_pdf(study, is_signed=True, hospital_name=hospital_name)
            zf.writestr(f"informe-{study.accession_number}.pdf", pdf_bytes)
            included += 1
    if included == 0:
        raise HTTPException(status_code=400, detail="No hay estudios aprobados seleccionados para exportar")
    buffer.seek(0)
    filename = f"informes-radreport-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.zip"
    return Response(
        content=buffer.getvalue(),
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Included-Count": str(included),
            "X-Skipped-Count": str(len(skipped)),
        },
    )


@router.get("/{study_id}", response_model=StudyResponse)
async def get_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = _study_query(study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    if not _can_view_study(study, current_user):
        raise HTTPException(status_code=403, detail="No tiene permiso para acceder a este estudio")

    return StudyResponse.model_validate(study)


@router.post("", response_model=StudyResponse, status_code=status.HTTP_201_CREATED)
async def create_study(
    study_data: StudyCreate,
    request: Request,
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

    # Estado inicial: RECIBIDO por defecto.
    # Un especialista/admin puede crear directamente REVISADO o APROBADO (informe propio).
    raw_status = study_data.status
    status_value = getattr(raw_status, "value", raw_status)
    initial_status = StudyStatus.RECIBIDO
    if status_value:
        if status_value == StudyStatus.APROBADO.value and current_user.role not in (UserRole.ESPECIALISTA, UserRole.ADMIN):
            raise HTTPException(status_code=403, detail="Solo especialistas pueden crear estudios aprobados directamente")
        initial_status = StudyStatus(status_value)

    study_dict = study_data.model_dump(exclude={"status"})
    study_dict["author_id"] = current_user.id
    study_dict["status"] = initial_status
    now = datetime.utcnow()
    if initial_status in (StudyStatus.REVISADO, StudyStatus.APROBADO):
        if not (study_dict.get("report_text") or "").strip():
            raise HTTPException(status_code=400, detail="El estudio debe tener un informe para estar revisado o aprobado")
        study_dict["dictated_at"] = now
        study_dict["author_signed_at"] = now
    if initial_status == StudyStatus.APROBADO:
        study_dict["reviewer_id"] = current_user.id
        study_dict["reviewer_signed_at"] = now
        study_dict["referring_physician"] = current_user.full_name

    study = Study(**study_dict)
    db.add(study)
    await db.commit()
    await db.refresh(study)

    # Audit log
    await log_study_action(
        db=db,
        study_id=study.id,
        action="create",
        user=current_user,
        new_values=study_dict,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await db.commit()

    # Reload with relationships
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
    ).where(Study.id == study.id)
    result = await db.execute(query)
    study = result.scalar_one()
    return StudyResponse.model_validate(study)


@router.patch("/{study_id}", response_model=StudyResponse)
async def update_study(
    study_id: UUID,
    study_data: StudyUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Actualiza un estudio.

    Flujo de 3 estados: RECIBIDO -> REVISADO -> APROBADO.
    - RECIBIDO: el residente/técnico/especialista escribe el informe (autoguardado).
    - REVISADO: el residente/técnico lo marcó listo; el especialista aprueba o devuelve.
    - APROBADO: final; solo se deshace la aprobación (vuelve a REVISADO).
    """
    query = _study_query(study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    old_values = {
        "status": study.status.value if study.status else None,
        "report_text": study.report_text,
        "structured_data": study.structured_data,
        "template_id": str(study.template_id) if study.template_id else None,
        "referring_physician": study.referring_physician,
        "study_description": study.study_description,
        "body_part": study.body_part,
        "priority": study.priority,
        "reviewer_id": str(study.reviewer_id) if study.reviewer_id else None,
        "review_notes": study.review_notes,
    }

    update_data = study_data.model_dump(exclude_unset=True)
    raw_new_status = update_data.get("status")
    new_status = _to_model_status(raw_new_status) if raw_new_status is not None else None
    if new_status is not None:
        update_data["status"] = new_status
    old_status = study.status

    is_admin = current_user.role == UserRole.ADMIN
    is_specialist = current_user.role == UserRole.ESPECIALISTA
    is_system_author = _is_system_authored(study)
    now = datetime.utcnow()

    if new_status is None or new_status == old_status:
        # Guardado normal de contenido/metadatos sin cambio de estado
        if not _can_edit_content(study, current_user):
            raise HTTPException(
                status_code=403,
                detail="No tiene permiso para modificar este estudio en su estado actual",
            )
        for field, value in update_data.items():
            setattr(study, field, value)
        # El primer guardado humano de un estudio importado (autor técnico) se queda con la autoría
        if old_status == StudyStatus.RECIBIDO and is_system_author and not is_admin:
            study.author_id = current_user.id

    else:
        prospective_report = (update_data.get("report_text", study.report_text) or "").strip()

        if old_status == StudyStatus.RECIBIDO and new_status == StudyStatus.REVISADO:
            # El autor termina el informe y lo envía a aprobación
            if not _can_edit_content(study, current_user):
                raise HTTPException(status_code=403, detail="Solo el autor del estudio puede marcarlo como revisado")
            await _validate_report_sections(
                db,
                study,
                prospective_report,
                update_data.get("structured_data", study.structured_data),
            )
            if is_system_author:
                study.author_id = current_user.id
            study.dictated_at = now
            study.author_signed_at = now
            study.reviewer_signed_at = None
            study.review_notes = None

        elif new_status == StudyStatus.APROBADO and old_status in (StudyStatus.RECIBIDO, StudyStatus.REVISADO):
            # El especialista aprueba (también puede escribir/aprobar directamente un estudio recibido)
            if not (is_specialist or is_admin):
                raise HTTPException(status_code=403, detail="Solo un especialista puede aprobar el estudio")
            if study.reviewer_id and study.reviewer_id != current_user.id and not is_admin:
                raise HTTPException(status_code=403, detail="Este estudio está asignado a otro especialista")
            await _validate_report_sections(
                db,
                study,
                prospective_report,
                update_data.get("structured_data", study.structured_data),
            )
            if old_status == StudyStatus.RECIBIDO and is_system_author:
                study.author_id = current_user.id
            if study.dictated_at is None:
                study.dictated_at = now
            if study.author_signed_at is None:
                study.author_signed_at = now
            study.review_notes = None

        elif old_status == StudyStatus.REVISADO and new_status == StudyStatus.RECIBIDO:
            # El especialista devuelve el estudio al autor con observaciones
            if not (is_specialist or is_admin):
                raise HTTPException(status_code=403, detail="Solo un especialista puede devolver el estudio")
            if study.reviewer_id and study.reviewer_id != current_user.id and not is_admin:
                raise HTTPException(status_code=403, detail="Este estudio está asignado a otro especialista")
            notes = (update_data.get("review_notes") or "").strip()
            study.review_notes = notes or "Devuelto para correcciones"
            study.reviewer_id = None
            study.reviewer_signed_at = None
            study.dictated_at = None
            study.author_signed_at = None

        elif old_status == StudyStatus.APROBADO and new_status == StudyStatus.REVISADO:
            # Deshacer aprobación (solo admin o el especialista que aprobó)
            if not (is_admin or (is_specialist and study.reviewer_id == current_user.id)):
                raise HTTPException(
                    status_code=403,
                    detail="Solo el especialista que aprobó el estudio o un admin puede deshacer la aprobación",
                )
            content_fields = {"report_text", "structured_data", "images_refs", "template_id"}
            if any(f in update_data for f in content_fields):
                raise HTTPException(status_code=400, detail="Deshaga la aprobación antes de modificar el informe")
            study.reviewer_id = None
            study.reviewer_signed_at = None

        else:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Transición de estado inválida: {old_status.value} -> {new_status.value}. "
                    "Flujo válido: RECIBIDO → REVISADO → APROBADO"
                ),
            )

        for field, value in update_data.items():
            setattr(study, field, value)

        # Asegurar campos críticos de la transición después de aplicar el resto de cambios
        if new_status == StudyStatus.APROBADO:
            study.reviewer_id = current_user.id
            study.reviewer_signed_at = now
            # El médico referente del informe es el especialista que aprueba
            study.referring_physician = current_user.full_name
            study.review_notes = None
        elif old_status == StudyStatus.REVISADO and new_status == StudyStatus.RECIBIDO:
            notes = (update_data.get("review_notes") or "").strip()
            study.review_notes = notes or "Devuelto para correcciones"
            study.reviewer_id = None
            study.reviewer_signed_at = None
            study.referring_physician = None
            study.dictated_at = None
            study.author_signed_at = None
        elif old_status == StudyStatus.APROBADO and new_status == StudyStatus.REVISADO:
            study.reviewer_id = None
            study.reviewer_signed_at = None
            study.referring_physician = None

    await db.commit()
    study = await _reload_study(db, study_id)

    # Notificaciones del flujo de trabajo
    try:
        transition = (
            (old_status.value, new_status.value)
            if new_status is not None and new_status != old_status
            else None
        )
        if transition == ("recibido", "revisado"):
            target_reviewer = study.reviewer_id
            if target_reviewer and target_reviewer != current_user.id:
                await send_notification(
                    db=db,
                    user_id=target_reviewer,
                    type="review_requested",
                    title="Estudio pendiente de aprobación",
                    message=f"El estudio {study.accession_number} está listo para su revisión y aprobación",
                    related_entity_type="Study",
                    related_entity_id=study.id,
                )
            elif not target_reviewer:
                specialist_result = await db.execute(
                    select(User).where(
                        User.role.in_([UserRole.ESPECIALISTA, UserRole.ADMIN]),
                        User.is_active.is_(True),
                        User.id != current_user.id,
                    )
                )
                for specialist in specialist_result.scalars().all():
                    await send_notification(
                        db=db,
                        user_id=specialist.id,
                        type="review_requested",
                        title="Estudio pendiente de aprobación",
                        message=f"El estudio {study.accession_number} está listo para revisión y aprobación",
                        related_entity_type="Study",
                        related_entity_id=study.id,
                    )
        elif transition and transition[1] == "aprobado":
            if study.author_id and study.author_id != current_user.id:
                await send_notification(
                    db=db,
                    user_id=study.author_id,
                    type="study_approved",
                    title="Estudio aprobado",
                    message=f"Su estudio {study.accession_number} ha sido aprobado por {current_user.full_name}",
                    related_entity_type="Study",
                    related_entity_id=study.id,
                )
        elif transition == ("revisado", "recibido"):
            if study.author_id and study.author_id != current_user.id:
                await send_notification(
                    db=db,
                    user_id=study.author_id,
                    type="study_returned",
                    title="Estudio devuelto para correcciones",
                    message=f"El estudio {study.accession_number} fue devuelto: {study.review_notes or 'revise el informe'}",
                    related_entity_type="Study",
                    related_entity_id=study.id,
                )
        else:
            old_reviewer = old_values.get("reviewer_id")
            new_reviewer = str(study.reviewer_id) if study.reviewer_id else None
            if new_reviewer and new_reviewer != old_reviewer and study.reviewer_id != current_user.id:
                await send_notification(
                    db=db,
                    user_id=study.reviewer_id,
                    type="study_assigned",
                    title="Estudio asignado",
                    message=f"Se le ha asignado el estudio {study.accession_number} para su revisión",
                    related_entity_type="Study",
                    related_entity_id=study.id,
                )
    except Exception as exc:  # Una notificación fallida no debe romper el guardado
        import logging
        logging.getLogger(__name__).warning("No se pudo crear notificación: %s", exc)

    # Audit log
    new_values = {
        "status": study.status.value if study.status else None,
        "report_text": study.report_text,
        "structured_data": study.structured_data,
        "template_id": str(study.template_id) if study.template_id else None,
        "referring_physician": study.referring_physician,
        "study_description": study.study_description,
        "body_part": study.body_part,
        "priority": study.priority,
        "reviewer_id": str(study.reviewer_id) if study.reviewer_id else None,
        "review_notes": study.review_notes,
    }
    await log_study_action(
        db=db,
        study_id=study.id,
        action="update",
        user=current_user,
        old_values=old_values,
        new_values=new_values,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await db.commit()

    return StudyResponse.model_validate(study)


async def _validate_report_sections(
    db: AsyncSession,
    study: Study,
    report_text: Optional[str],
    structured_data: Optional[dict],
) -> None:
    """Valida secciones requeridas usando el catálogo de código o una plantilla personalizada."""
    if not (report_text or "").strip():
        raise HTTPException(status_code=400, detail="El estudio debe tener un informe antes de ser revisado o aprobado")

    template = get_builtin_template(str(study.template_id)) if study.template_id else None
    if template is None and study.template_id:
        result = await db.execute(select(Template).where(Template.id == study.template_id))
        template = result.scalar_one_or_none()

    template_sections = (
        template.get("sections") if isinstance(template, dict)
        else (template.sections if template else [])
    ) or []
    if template_sections and structured_data:
        missing = []
        for section in template_sections:
            if not section.get("required"):
                continue
            section_id = section.get("id")
            value = structured_data.get(section_id) if isinstance(structured_data, dict) else None
            if not str(value or "").strip():
                missing.append(section.get("label") or section_id or "sección")
        if missing:
            raise HTTPException(
                status_code=400,
                detail=f"Complete las secciones requeridas antes de continuar: {', '.join(missing)}",
            )


@router.post("/{study_id}/sign", response_model=StudyResponse)
async def sign_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Especialista aprueba el estudio (RECIBIDO/REVISADO -> APROBADO)."""
    query = _study_query(study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    if current_user.role not in (UserRole.ESPECIALISTA, UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Solo un especialista puede aprobar el estudio")

    if study.status == StudyStatus.APROBADO:
        raise HTTPException(status_code=400, detail="El estudio ya está aprobado")

    if study.status not in (StudyStatus.RECIBIDO, StudyStatus.REVISADO):
        raise HTTPException(status_code=400, detail="Estado de estudio no válido para aprobar")

    if study.reviewer_id and study.reviewer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Este estudio está asignado a otro especialista")

    if not (study.report_text or "").strip():
        raise HTTPException(status_code=400, detail="El estudio debe tener un informe antes de ser aprobado")

    now = datetime.utcnow()
    if study.status == StudyStatus.RECIBIDO and _is_system_authored(study):
        study.author_id = current_user.id
    if study.dictated_at is None:
        study.dictated_at = now
    if study.author_signed_at is None:
        study.author_signed_at = now

    study.status = StudyStatus.APROBADO
    study.reviewer_id = current_user.id
    study.reviewer_signed_at = now
    # El médico referente del informe es el especialista que aprueba
    study.referring_physician = current_user.full_name
    study.review_notes = None

    await db.commit()
    study = await _reload_study(db, study_id)

    # Notificar al autor (si es otro usuario)
    if study.author_id and study.author_id != current_user.id:
        await send_notification(
            db=db,
            user_id=study.author_id,
            type="study_approved",
            title="Estudio aprobado",
            message=f"Su estudio {study.accession_number} ha sido aprobado por {current_user.full_name}",
            related_entity_type="Study",
            related_entity_id=study.id
        )

    return StudyResponse.model_validate(study)


@router.post("/{study_id}/unsign", response_model=StudyResponse)
async def unsign_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Especialista deshace la aprobación (APROBADO -> REVISADO)."""
    query = _study_query(study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    if current_user.role not in (UserRole.ESPECIALISTA, UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Solo un especialista puede deshacer la aprobación")

    if study.status != StudyStatus.APROBADO:
        raise HTTPException(status_code=400, detail="El estudio debe estar aprobado para deshacer la aprobación")

    if study.reviewer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Solo el especialista que aprobó puede deshacer la aprobación")

    study.status = StudyStatus.REVISADO
    study.reviewer_id = None
    study.reviewer_signed_at = None
    study.referring_physician = None
    await db.commit()
    study = await _reload_study(db, study_id)

    return StudyResponse.model_validate(study)


@router.post("/{study_id}/duplicate", response_model=StudyResponse)
async def duplicate_study(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Duplicate a study - creates a new study with same patient/template, clears report_text"""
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

    # Create new study with same data but new accession number and cleared report
    study_dict = {
        "patient_id": study.patient_id,
        "referring_physician": study.referring_physician,
        "modality": study.modality,
        "study_description": study.study_description,
        "body_part": study.body_part,
        "study_date": study.study_date,
        "study_time": study.study_time,
        "priority": study.priority,
        "template_id": study.template_id,
        "report_text": "",  # Clear report text
        "structured_data": {},
        "status": StudyStatus.RECIBIDO,
        "author_id": current_user.id,
        "reviewer_id": None,
    }

    # Generate new accession number
    study_dict["accession_number"] = await generate_accession_number(db)

    new_study = Study(**study_dict)
    db.add(new_study)
    await db.commit()
    await db.refresh(new_study)

    # Reload with relationships
    query = select(Study).options(
        selectinload(Study.patient),
        selectinload(Study.author),
        selectinload(Study.reviewer),
        selectinload(Study.template)
    ).where(Study.id == new_study.id)
    result = await db.execute(query)
    new_study = result.scalar_one()
    return StudyResponse.model_validate(new_study)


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
    download: bool = Query(False, description="Forzar descarga (attachment) en lugar de vista previa (inline)"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Generate and return PDF for a study.
    - Only APROBADO studies can be previewed/printed or downloaded.
    """
    query = _study_query(study_id)
    result = await db.execute(query)
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    if not _can_view_study(study, current_user):
        raise HTTPException(status_code=403, detail="No tiene permiso para acceder a este estudio")

    # Descarga e impresión desbloqueadas únicamente en estado APROBADO
    if study.status != StudyStatus.APROBADO:
        raise HTTPException(
            status_code=403,
            detail="El estudio debe estar aprobado para descargar o imprimir el informe."
        )

    # Hospital name comes from the app configuration (not hardcoded)
    hospital_result = await db.execute(
        select(SystemConfig).where(SystemConfig.key == "general.hospital_name")
    )
    hospital_config = hospital_result.scalar_one_or_none()
    hospital_name = (hospital_config.value if hospital_config and hospital_config.value else None) or "Hospital"

    pdf_bytes = generate_study_pdf(study, is_signed=True, hospital_name=hospital_name)

    from fastapi.responses import Response
    disposition = "attachment" if download else "inline"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'{disposition}; filename="informe-{study.accession_number}.pdf"'
        }
    )

@router.post("/{study_id}/assign", response_model=StudyResponse)
async def assign_study(
    study_id: UUID,
    payload: StudyAssignRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Asigna o reasigna un estudio a un usuario, registrando motivo y auditoría."""
    if current_user.role not in (UserRole.ADMIN, UserRole.ESPECIALISTA):
        raise HTTPException(status_code=403, detail="Solo especialistas o administradores pueden asignar estudios")

    result = await db.execute(_study_query(study_id))
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    assignee_id = payload.assignee_id or payload.radiologist_id
    assignee = None
    if assignee_id is not None:
        assignee_result = await db.execute(select(User).where(User.id == assignee_id))
        assignee = assignee_result.scalar_one_or_none()
        if not assignee:
            raise HTTPException(status_code=404, detail="Usuario asignado no encontrado")
        if not assignee.is_active:
            raise HTTPException(status_code=400, detail="El usuario asignado no está activo")

    old_assignee_id = str(study.assignee_id) if study.assignee_id else None
    new_assignee_id = str(assignee_id) if assignee_id else None
    if old_assignee_id == new_assignee_id:
        return StudyResponse.model_validate(study)

    reason = (payload.reason or "").strip() or None
    study.assignee_id = assignee_id
    await db.commit()
    study = await _reload_study(db, study_id)

    await log_study_action(
        db=db,
        study_id=study.id,
        action="assign",
        user=current_user,
        old_values={"assignee_id": old_assignee_id},
        new_values={
            "assignee_id": new_assignee_id,
            "assignee_name": assignee.full_name if assignee else None,
            "reason": reason,
        },
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await db.commit()

    if assignee and assignee.id != current_user.id:
        try:
            await send_notification(
                db=db,
                user_id=assignee.id,
                type="study_assigned",
                title="Estudio asignado",
                message=f"Se le ha asignado el estudio {study.accession_number}" + (f": {reason}" if reason else ""),
                related_entity_type="Study",
                related_entity_id=study.id,
            )
        except Exception as exc:
            import logging
            logging.getLogger(__name__).warning("No se pudo crear notificación de asignación: %s", exc)

    return StudyResponse.model_validate(study)


@router.get("/{study_id}/comments", response_model=List[StudyCommentResponse])
async def list_study_comments(
    study_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Lista los comentarios internos de un estudio."""
    result = await db.execute(_study_query(study_id))
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")
    if not _can_view_study(study, current_user):
        raise HTTPException(status_code=403, detail="No tiene permiso para ver este estudio")

    comments_result = await db.execute(
        select(StudyComment).options(selectinload(StudyComment.author))
        .where(StudyComment.study_id == study_id)
        .order_by(StudyComment.created_at.asc())
    )
    return [StudyCommentResponse.model_validate(c) for c in comments_result.scalars().all()]


@router.post("/{study_id}/comments", response_model=StudyCommentResponse, status_code=status.HTTP_201_CREATED)
async def create_study_comment(
    study_id: UUID,
    payload: StudyCommentCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Añade un comentario interno a un estudio."""
    result = await db.execute(_study_query(study_id))
    study = result.scalar_one_or_none()
    if not study:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")
    if not _can_view_study(study, current_user):
        raise HTTPException(status_code=403, detail="No tiene permiso para comentar este estudio")

    content = payload.content.strip()
    if not content:
        raise HTTPException(status_code=400, detail="El comentario no puede estar vacío")

    comment = StudyComment(study_id=study_id, author_id=current_user.id, content=content)
    db.add(comment)
    await db.commit()
    await db.refresh(comment)

    await log_study_action(
        db=db,
        study_id=study.id,
        action="comment",
        user=current_user,
        new_values={"comment_id": str(comment.id), "content": content},
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await db.commit()

    comment_result = await db.execute(
        select(StudyComment).options(selectinload(StudyComment.author)).where(StudyComment.id == comment.id)
    )
    return StudyCommentResponse.model_validate(comment_result.scalar_one())
