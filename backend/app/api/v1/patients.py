from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_active_user, require_role
from app.database import get_db
from app.models import Patient, UserRole
from app.schemas import PatientCreate, PatientUpdate, PatientResponse, PatientListResponse

router = APIRouter()


@router.get("", response_model=PatientListResponse)
async def list_patients(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = Query(None, description="Buscar por MRN, CI, nombre o apellido"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = select(Patient)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Patient.mrn.ilike(search_term),
                Patient.ci.ilike(search_term),
                Patient.first_name.ilike(search_term),
                Patient.last_name.ilike(search_term),
            )
        )
    
    # Total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0
    
    query = query.offset(skip).limit(limit).order_by(Patient.created_at.desc())
    result = await db.execute(query)
    patients = result.scalars().all()
    
    page = skip // limit + 1
    return PatientListResponse(
        items=[PatientResponse.model_validate(p) for p in patients],
        total=total,
        page=page,
        page_size=limit,
    )


@router.get("/duplicates")
async def list_patient_duplicates(
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Detecta posibles pacientes duplicados por CI, teléfono o nombre + fecha de nacimiento."""
    import re
    import unicodedata

    # Ignorar filas corruptas con id no textual (p.ej. importaciones PACS defectuosas)
    result = await db.execute(select(Patient).where(func.typeof(Patient.id) == "text"))
    patients = result.scalars().all()

    def norm_text(value: Optional[str]) -> str:
        if not value:
            return ""
        value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
        value = re.sub(r"[^a-zA-Z0-9 ]", " ", value.lower())
        return " ".join(value.split())

    groups: dict = {}
    for patient in patients:
        # Omitir registros corruptos importados desde PACS que no cumplen el esquema
        # (id no UUID, MRN excesivamente largo, etc.): no son ficheros operables desde la UI.
        try:
            p = PatientResponse.model_validate(patient)
        except Exception:
            continue

        keys = []
        if patient.ci and norm_text(patient.ci):
            keys.append(("ci", f"CI: {patient.ci.strip()}", norm_text(patient.ci)))
        phone_digits = re.sub(r"\D", "", patient.phone or "")
        if len(phone_digits) >= 7:
            keys.append(("phone", f"Teléfono: {phone_digits[-8:]}", phone_digits[-8:]))
        name_key = f"{norm_text(patient.last_name)} {norm_text(patient.first_name)}".strip()
        birth_year = patient.birth_date.year if patient.birth_date else 0
        placeholder_names = {"desconocido n a", "desconocido", "n a", "sin nombre", "sin datos"}
        if (
            name_key
            and birth_year > 1900
            and name_key not in placeholder_names
            and len(name_key) >= 5
        ):
            birth_key = patient.birth_date.date().isoformat()
            keys.append(("name_birth", f"Nombre y fecha de nacimiento: {birth_key}", f"{name_key}|{birth_key}"))
        for kind, label, key in keys:
            bucket = groups.setdefault((kind, key), {"reason": kind, "label": label, "patients": {}})
            bucket["patients"][str(p.id)] = p

    # Una pareja puede coincidir por varios criterios: consolidar por conjunto de IDs
    merged: dict = {}
    for (kind, _key), bucket in groups.items():
        ids = sorted(bucket["patients"].keys())
        if len(ids) < 2:
            continue
        sig = "|".join(ids)
        if sig not in merged:
            merged[sig] = {
                "id": sig,
                "reasons": [],
                "labels": [],
                "patients": [bucket["patients"][i] for i in ids],
            }
        merged[sig]["reasons"].append(kind)
        merged[sig]["labels"].append(bucket["label"])

    priority_reason = {"ci": 0, "phone": 1, "name_birth": 2}
    ordered = sorted(
        merged.values(),
        key=lambda g: (
            min(priority_reason.get(r, 9) for r in g["reasons"]),
            -len(g["patients"]),
        ),
    )
    total_groups = len(ordered)
    page_items = ordered[offset: offset + limit]
    return {
        "items": page_items,
        "total_groups": total_groups,
        "limit": limit,
        "offset": offset,
    }


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return PatientResponse.model_validate(patient)


@router.get("/mrn/{mrn}", response_model=PatientResponse)
async def get_patient_by_mrn(
    mrn: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    result = await db.execute(select(Patient).where(Patient.mrn == mrn))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return PatientResponse.model_validate(patient)


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_data: PatientCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # Check MRN unique
    result = await db.execute(select(Patient).where(Patient.mrn == patient_data.mrn))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="El MRN ya existe")

    if patient_data.ci:
        result = await db.execute(select(Patient).where(Patient.ci == patient_data.ci))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="El CI ya está registrado")

    patient = Patient(**patient_data.model_dump())
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    return PatientResponse.model_validate(patient)


@router.patch("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: UUID,
    patient_data: PatientUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    update_data = patient_data.model_dump(exclude_unset=True)
    if "ci" in update_data and update_data["ci"]:
        existing = await db.execute(
            select(Patient).where(Patient.ci == update_data["ci"], Patient.id != patient_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="El CI ya está registrado")

    for field, value in update_data.items():
        setattr(patient, field, value)

    await db.commit()
    await db.refresh(patient)
    return PatientResponse.model_validate(patient)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_patient(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN))
):
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    await db.delete(patient)
    await db.commit()