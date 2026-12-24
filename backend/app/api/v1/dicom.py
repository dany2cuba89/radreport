"""
DICOM API endpoints for MWL SCP and PACS integration (XAVIA, IMEDIG, Unified).
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging

from app.services.mwl_scp import get_mwl_scp, start_mwl_scp, stop_mwl_scp
from app.services.xavia_dicom import get_xavia_client
from app.services.imedig_dicom import get_imedig_client
from app.services.unified_dicom import get_unified_dicom_service
from app.auth import get_current_active_user, get_sync_system_user
from app.database import get_db
from app.models import User, UserRole
from sqlalchemy import select

logger = logging.getLogger(__name__)

router = APIRouter(tags=["DICOM"])


# Dependency for current user
async def get_current_user(current_user: User = Depends(get_current_active_user)) -> User:
    return current_user


# --- MWL SCP Control ---

class MWLConfig(BaseModel):
    ae_title: str = "RADREPORT_MWL"
    port: int = 104
    bind_address: str = "127.0.0.1"
    allowed_ae_titles: List[str] = []


class MWLStatusResponse(BaseModel):
    running: bool
    ae_title: Optional[str] = None
    port: Optional[int] = None
    bind_address: Optional[str] = None


@router.get("/mwl/status", response_model=MWLStatusResponse)
def get_mwl_status(current_user: User = Depends(get_current_user)):
    """Get MWL SCP service status."""
    mwl = get_mwl_scp()
    return MWLStatusResponse(
        running=mwl.running,
        ae_title=mwl.ae_title if mwl.running else None,
        port=mwl.port if mwl.running else None,
        bind_address=mwl.bind_address if mwl.running else None,
    )


@router.post("/mwl/start")
def start_mwl_service(
    config: MWLConfig,
    current_user: User = Depends(get_current_user),
):
    """Start MWL SCP service."""
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Only admin can start MWL SCP")

    mwl = start_mwl_scp(
        ae_title=config.ae_title,
        port=config.port,
        bind_address=config.bind_address,
        allowed_ae_titles=config.allowed_ae_titles,
    )
    return {
        "message": "MWL SCP started",
        "ae_title": mwl.ae_title,
        "port": mwl.port,
        "bind_address": mwl.bind_address,
    }


@router.post("/mwl/stop")
def stop_mwl_service(current_user: User = Depends(get_current_user)):
    """Stop MWL SCP service."""
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Only admin can stop MWL SCP")

    stop_mwl_scp()
    return {"message": "MWL SCP stopped"}


# --- Common Query Models ---

class PacsStudyQuery(BaseModel):
    patient_name: str = "*"
    patient_id: str = ""
    study_date: str = ""
    study_date_from: str = ""
    study_date_to: str = ""
    modality: str = ""
    study_instance_uid: str = ""
    max_results: int = 500


class PacsPatientQuery(BaseModel):
    patient_name: str = "*"
    patient_id: str = ""
    max_results: int = 500


# --- Unified PACS Endpoints (queries all configured servers) ---

@router.get("/pacs/verify")
def verify_all_pacs(current_user: User = Depends(get_current_user)):
    """Verify connectivity with all configured PACS servers (C-ECHO)."""
    service = get_unified_dicom_service()
    results = service.verify_all()
    return {
        "servers": results,
        "all_connected": all(results.values()) if results else False,
    }


@router.post("/pacs/studies", response_model=List[Dict[str, Any]])
def query_pacs_studies(
    query: PacsStudyQuery,
    servers: Optional[List[str]] = Query(None, description="Optional list of server names to query (e.g., XAVIA, IMEDIG)"),
    current_user: User = Depends(get_current_user),
):
    """Query all configured PACS servers for studies, merge and deduplicate results."""
    service = get_unified_dicom_service()
    studies = service.find_studies(
        patient_name=query.patient_name,
        patient_id=query.patient_id,
        study_date=query.study_date,
        study_date_from=query.study_date_from,
        study_date_to=query.study_date_to,
        modality=query.modality,
        study_instance_uid=query.study_instance_uid,
        max_results=query.max_results,
        servers=servers,
    )
    return studies


@router.post("/pacs/patients", response_model=List[Dict[str, Any]])
def query_pacs_patients(
    query: PacsPatientQuery,
    servers: Optional[List[str]] = Query(None),
    current_user: User = Depends(get_current_user),
):
    """Query all configured PACS servers for patients, merge and deduplicate results."""
    service = get_unified_dicom_service()
    patients = service.find_patients(
        patient_name=query.patient_name,
        patient_id=query.patient_id,
        max_results=query.max_results,
        servers=servers,
    )
    return patients


@router.get("/pacs/studies/{study_instance_uid}/series", response_model=List[Dict[str, Any]])
def query_pacs_series(
    study_instance_uid: str,
    servers: Optional[List[str]] = Query(None),
    current_user: User = Depends(get_current_user),
):
    """Query all configured PACS servers for series within a study."""
    service = get_unified_dicom_service()
    series = service.find_series(
        study_instance_uid=study_instance_uid,
        max_results=500,
        servers=servers,
    )
    return series


@router.post("/pacs/sync")
def sync_from_pacs(
    study_date_from: str = Query(..., description="Start date YYYYMMDD"),
    study_date_to: str = Query(..., description="End date YYYYMMDD"),
    modality: str = Query(""),
    servers: Optional[List[str]] = Query(None, description="Optional list of server names"),
    current_user: User = Depends(get_current_user),
):
    """
    Sync studies from all configured PACS servers to RadReport.
    Creates/updates patients and studies in RadReport database.
    """
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality
    from uuid import uuid4
    from datetime import datetime

    service = get_unified_dicom_service()

    studies = service.find_studies_by_date_range(
        study_date_from=study_date_from,
        study_date_to=study_date_to,
        modality=modality,
        max_results=5000,
        servers=servers,
    )

    db = SessionLocal()
    try:
        # Get system user for sync operations
        from app.auth import get_settings
        settings = get_settings()
        system_user = db.execute(
            select(User).where(User.username == settings.sync_system_username)
        ).scalar_one_or_none()
        if not system_user:
            system_user = User(
                username=settings.sync_system_username,
                full_name="System Sync User",
                role=UserRole.TECNICO,
                hashed_password=get_password_hash(""),
                is_active=True,
                email="system@radreport.local",
            )
            db.add(system_user)
            db.commit()
            db.refresh(system_user)
        system_user_id = system_user.id

        created = 0
        updated = 0
        errors = 0

        logger.info(f"PACS returned {len(studies)} unique studies from servers: {servers or 'all'}")

        # Track UIDs created in this batch to handle duplicates within same response
        batch_uids = set()

        for pacs_study in studies:
            try:
                # Parse patient name (DICOM format: LastName^FirstName^Middle^Prefix^Suffix)
                patient_name_dicom = pacs_study.get('patient_name', '')
                if '^' in patient_name_dicom:
                    parts = patient_name_dicom.split('^')
                    last_name = parts[0] if parts[0] else ''
                    first_name = parts[1] if len(parts) > 1 and parts[1] else ''
                else:
                    last_name = patient_name_dicom
                    first_name = ''

                # Find or create patient
                patient_id_dicom = pacs_study.get('patient_id', '')
                patient = None
                if patient_id_dicom:
                    patient = db.query(Patient).filter(Patient.mrn == patient_id_dicom).first()

                if not patient:
                    patient = Patient(
                        mrn=patient_id_dicom or f"PACS-{uuid4().hex[:8]}",
                        first_name=first_name or 'Desconocido',
                        last_name=last_name or 'Paciente',
                        birth_date=datetime.strptime(pacs_study['patient_birth_date'], '%Y%m%d') if pacs_study.get('patient_birth_date') else None,
                        sex=pacs_study.get('patient_sex', 'O') or 'O',
                    )
                    db.add(patient)
                    db.flush()
                    created += 1
                else:
                    # Update patient info
                    patient.first_name = first_name or patient.first_name
                    patient.last_name = last_name or patient.last_name
                    updated += 1

                # Find or create study
                accession_number = pacs_study.get('accession_number', '')
                study_instance_uid = pacs_study.get('study_instance_uid', '')
                source_pacs = pacs_study.get('source_pacs', 'UNKNOWN')

                # Check if we already created this UID in this batch (handles duplicates)
                if study_instance_uid in batch_uids:
                    logger.warning(f"Study {study_instance_uid} already created in this batch, skipping")
                    errors += 1
                    continue

                study = None
                if accession_number:
                    study = db.query(Study).filter(Study.accession_number == accession_number).first()
                if not study and study_instance_uid:
                    study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                # If study exists but belongs to a different patient, skip (data inconsistency in PACS)
                if study and study.patient_id != patient.id:
                    logger.warning(f"Study {study_instance_uid} exists with different patient, skipping")
                    errors += 1
                    continue

                if not study:
                    # Map modality
                    modality_str = pacs_study.get('modalities_in_study', '') or pacs_study.get('modality', '') or 'OT'
                    try:
                        modality_enum = Modality(modality_str)
                    except ValueError:
                        modality_enum = Modality.OT

                    study = Study(
                        accession_number=accession_number or f"PACS-{uuid4().hex[:8]}",
                        patient_id=patient.id,
                        author_id=system_user_id,
                        study_instance_uid=study_instance_uid,
                        modality=modality_enum,
                        study_description=pacs_study.get('study_description', ''),
                        referring_physician=pacs_study.get('referring_physician', ''),
                        study_date=datetime.strptime(pacs_study['study_date'], '%Y%m%d') if pacs_study.get('study_date') else None,
                        study_time=pacs_study.get('study_time', ''),
                        status=StudyStatus.RECIBIDO,
                    )
                    db.add(study)
                    created += 1
                    batch_uids.add(study_instance_uid)
                else:
                    # Update study info
                    study.patient_id = patient.id
                    study.study_description = pacs_study.get('study_description', '') or study.study_description
                    if study.status != StudyStatus.APROBADO:
                        study.referring_physician = pacs_study.get('referring_physician', '') or study.referring_physician
                    study.study_date = datetime.strptime(pacs_study['study_date'], '%Y%m%d') if pacs_study.get('study_date') else study.study_date
                    study.study_time = pacs_study.get('study_time', '') or study.study_time
                    updated += 1

            except Exception as e:
                logger.error(f"Error syncing study {pacs_study.get('study_instance_uid', 'unknown')} from {pacs_study.get('source_pacs', 'UNKNOWN')}: {e}")
                errors += 1

        db.commit()
        return {
            "message": "Sync completed",
            "servers_queried": servers or "all",
            "studies_processed": len(studies),
            "created": created,
            "updated": updated,
            "errors": errors,
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


# --- XAVIA-specific Endpoints ---

@router.post("/xavia/verify")
def verify_xavia(current_user: User = Depends(get_current_user)):
    """Verify connectivity with XAVIA PACS (C-ECHO)."""
    client = get_xavia_client()
    success = client.verify()
    return {
        "connected": success,
        "host": client.host,
        "port": client.port,
        "called_ae": client.called_ae,
        "server": "XAVIA",
    }


@router.post("/xavia/studies", response_model=List[Dict[str, Any]])
def query_xavia_studies(
    query: PacsStudyQuery,
    current_user: User = Depends(get_current_user),
):
    """Query XAVIA for studies using C-FIND."""
    client = get_xavia_client()
    studies = client.find_studies(
        patient_name=query.patient_name,
        patient_id=query.patient_id,
        study_date=query.study_date,
        study_date_from=query.study_date_from,
        study_date_to=query.study_date_to,
        modality=query.modality,
        study_instance_uid=query.study_instance_uid,
        max_results=query.max_results,
    )
    # Add source tag
    for s in studies:
        s['source_pacs'] = 'XAVIA'
    return studies


@router.post("/xavia/patients", response_model=List[Dict[str, Any]])
def query_xavia_patients(
    query: PacsPatientQuery,
    current_user: User = Depends(get_current_user),
):
    """Query XAVIA for patients using C-FIND."""
    client = get_xavia_client()
    patients = client.find_patients(
        patient_name=query.patient_name,
        patient_id=query.patient_id,
        max_results=query.max_results,
    )
    for p in patients:
        p['source_pacs'] = 'XAVIA'
    return patients


@router.get("/xavia/studies/{study_instance_uid}/series", response_model=List[Dict[str, Any]])
def query_xavia_series(
    study_instance_uid: str,
    current_user: User = Depends(get_current_user),
):
    """Query XAVIA for series within a study."""
    client = get_xavia_client()
    series = client.find_series(study_instance_uid)
    for s in series:
        s['source_pacs'] = 'XAVIA'
    return series


@router.post("/sync/from-xavia")
def sync_from_xavia(
    study_date_from: str = Query(..., description="Start date YYYYMMDD"),
    study_date_to: str = Query(..., description="End date YYYYMMDD"),
    modality: str = Query(""),
    current_user: User = Depends(get_current_user),
):
    """Sync studies from XAVIA to RadReport (legacy endpoint)."""
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality
    from uuid import uuid4
    from datetime import datetime

    client = get_xavia_client()

    studies = client.find_studies_by_date_range(
        study_date_from=study_date_from,
        study_date_to=study_date_to,
        modality=modality,
        max_results=5000,
    )

    db = SessionLocal()
    try:
        # Get system user for sync operations
        from app.auth import get_settings
        settings = get_settings()
        system_user = db.execute(
            select(User).where(User.username == settings.sync_system_username)
        ).scalar_one_or_none()
        if not system_user:
            system_user = User(
                username=settings.sync_system_username,
                full_name="System Sync User",
                role=UserRole.TECNICO,
                hashed_password=get_password_hash(""),
                is_active=True,
                email="system@radreport.local",
            )
            db.add(system_user)
            db.commit()
            db.refresh(system_user)
        system_user_id = system_user.id

        created = 0
        updated = 0
        errors = 0
        batch_uids = set()

        for xavia_study in studies:
            try:
                patient_name_dicom = xavia_study.get('patient_name', '')
                if '^' in patient_name_dicom:
                    parts = patient_name_dicom.split('^')
                    last_name = parts[0] if parts[0] else ''
                    first_name = parts[1] if len(parts) > 1 and parts[1] else ''
                else:
                    last_name = patient_name_dicom
                    first_name = ''

                patient_id_dicom = xavia_study.get('patient_id', '')
                patient = None
                if patient_id_dicom:
                    patient = db.query(Patient).filter(Patient.mrn == patient_id_dicom).first()

                if not patient:
                    patient = Patient(
                        mrn=patient_id_dicom or f"XAVIA-{uuid4().hex[:8]}",
                        first_name=first_name or 'Desconocido',
                        last_name=last_name or 'Paciente',
                        birth_date=datetime.strptime(xavia_study['patient_birth_date'], '%Y%m%d') if xavia_study.get('patient_birth_date') else None,
                        sex=xavia_study.get('patient_sex', 'O') or 'O',
                    )
                    db.add(patient)
                    db.flush()
                    created += 1
                else:
                    patient.first_name = first_name or patient.first_name
                    patient.last_name = last_name or patient.last_name
                    updated += 1

                accession_number = xavia_study.get('accession_number', '')
                study_instance_uid = xavia_study.get('study_instance_uid', '')

                if study_instance_uid in batch_uids:
                    errors += 1
                    continue

                study = None
                if accession_number:
                    study = db.query(Study).filter(Study.accession_number == accession_number).first()
                if not study and study_instance_uid:
                    study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                if study and study.patient_id != patient.id:
                    errors += 1
                    continue

                if not study:
                    modality_str = xavia_study.get('modalities_in_study', '') or xavia_study.get('modality', '') or 'OT'
                    try:
                        modality_enum = Modality(modality_str)
                    except ValueError:
                        modality_enum = Modality.OT

                    study = Study(
                        accession_number=accession_number or f"XAVIA-{uuid4().hex[:8]}",
                        patient_id=patient.id,
                        author_id=system_user_id,
                        study_instance_uid=study_instance_uid,
                        modality=modality_enum,
                        study_description=xavia_study.get('study_description', ''),
                        referring_physician=xavia_study.get('referring_physician', ''),
                        study_date=datetime.strptime(xavia_study['study_date'], '%Y%m%d') if xavia_study.get('study_date') else None,
                        study_time=xavia_study.get('study_time', ''),
                        status=StudyStatus.RECIBIDO,
                    )
                    db.add(study)
                    created += 1
                    batch_uids.add(study_instance_uid)
                else:
                    study.patient_id = patient.id
                    study.study_description = xavia_study.get('study_description', '') or study.study_description
                    if study.status != StudyStatus.APROBADO:
                        study.referring_physician = xavia_study.get('referring_physician', '') or study.referring_physician
                    study.study_date = datetime.strptime(xavia_study['study_date'], '%Y%m%d') if xavia_study.get('study_date') else study.study_date
                    study.study_time = xavia_study.get('study_time', '') or study.study_time
                    updated += 1

            except Exception as e:
                logger.error(f"Error syncing XAVIA study {xavia_study.get('study_instance_uid', 'unknown')}: {e}")
                errors += 1

        db.commit()
        return {
            "message": "XAVIA sync completed",
            "studies_processed": len(studies),
            "created": created,
            "updated": updated,
            "errors": errors,
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


# --- IMEDIG-specific Endpoints ---

@router.post("/imedig/verify")
def verify_imedig(current_user: User = Depends(get_current_user)):
    """Verify connectivity with IMEDIG PACS (C-ECHO)."""
    client = get_imedig_client()
    success = client.verify()
    return {
        "connected": success,
        "host": client.host,
        "port": client.port,
        "called_ae": client.called_ae,
        "server": "IMEDIG",
    }


@router.post("/imedig/studies", response_model=List[Dict[str, Any]])
def query_imedig_studies(
    query: PacsStudyQuery,
    current_user: User = Depends(get_current_user),
):
    """Query IMEDIG for studies using C-FIND."""
    client = get_imedig_client()
    studies = client.find_studies(
        patient_name=query.patient_name,
        patient_id=query.patient_id,
        study_date=query.study_date,
        study_date_from=query.study_date_from,
        study_date_to=query.study_date_to,
        modality=query.modality,
        study_instance_uid=query.study_instance_uid,
        max_results=query.max_results,
    )
    for s in studies:
        s['source_pacs'] = 'IMEDIG'
    return studies


@router.post("/imedig/patients", response_model=List[Dict[str, Any]])
def query_imedig_patients(
    query: PacsPatientQuery,
    current_user: User = Depends(get_current_user),
):
    """Query IMEDIG for patients using C-FIND."""
    client = get_imedig_client()
    patients = client.find_patients(
        patient_name=query.patient_name,
        patient_id=query.patient_id,
        max_results=query.max_results,
    )
    for p in patients:
        p['source_pacs'] = 'IMEDIG'
    return patients


@router.get("/imedig/studies/{study_instance_uid}/series", response_model=List[Dict[str, Any]])
def query_imedig_series(
    study_instance_uid: str,
    current_user: User = Depends(get_current_user),
):
    """Query IMEDIG for series within a study."""
    client = get_imedig_client()
    series = client.find_series(study_instance_uid)
    for s in series:
        s['source_pacs'] = 'IMEDIG'
    return series


@router.post("/sync/from-imedig")
def sync_from_imedig(
    study_date_from: str = Query(..., description="Start date YYYYMMDD"),
    study_date_to: str = Query(..., description="End date YYYYMMDD"),
    modality: str = Query(""),
    current_user: User = Depends(get_current_user),
):
    """Sync studies from IMEDIG to RadReport."""
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality
    from uuid import uuid4
    from datetime import datetime

    client = get_imedig_client()

    studies = client.find_studies_by_date_range(
        study_date_from=study_date_from,
        study_date_to=study_date_to,
        modality=modality,
        max_results=5000,
    )

    db = SessionLocal()
    try:
        # Get system user for sync operations
        from app.auth import get_settings
        settings = get_settings()
        system_user = db.execute(
            select(User).where(User.username == settings.sync_system_username)
        ).scalar_one_or_none()
        if not system_user:
            system_user = User(
                username=settings.sync_system_username,
                full_name="System Sync User",
                role=UserRole.TECNICO,
                hashed_password=get_password_hash(""),
                is_active=True,
                email="system@radreport.local",
            )
            db.add(system_user)
            db.commit()
            db.refresh(system_user)
        system_user_id = system_user.id

        created = 0
        updated = 0
        errors = 0
        batch_uids = set()

        for imedig_study in studies:
            try:
                patient_name_dicom = imedig_study.get('patient_name', '')
                if '^' in patient_name_dicom:
                    parts = patient_name_dicom.split('^')
                    last_name = parts[0] if parts[0] else ''
                    first_name = parts[1] if len(parts) > 1 and parts[1] else ''
                else:
                    last_name = patient_name_dicom
                    first_name = ''

                patient_id_dicom = imedig_study.get('patient_id', '')
                patient = None
                if patient_id_dicom:
                    patient = db.query(Patient).filter(Patient.mrn == patient_id_dicom).first()

                if not patient:
                    patient = Patient(
                        mrn=patient_id_dicom or f"IMEDIG-{uuid4().hex[:8]}",
                        first_name=first_name or 'Desconocido',
                        last_name=last_name or 'Paciente',
                        birth_date=datetime.strptime(imedig_study['patient_birth_date'], '%Y%m%d') if imedig_study.get('patient_birth_date') else None,
                        sex=imedig_study.get('patient_sex', 'O') or 'O',
                    )
                    db.add(patient)
                    db.flush()
                    created += 1
                else:
                    patient.first_name = first_name or patient.first_name
                    patient.last_name = last_name or patient.last_name
                    updated += 1

                accession_number = imedig_study.get('accession_number', '')
                study_instance_uid = imedig_study.get('study_instance_uid', '')

                if study_instance_uid in batch_uids:
                    errors += 1
                    continue

                study = None
                if accession_number:
                    study = db.query(Study).filter(Study.accession_number == accession_number).first()
                if not study and study_instance_uid:
                    study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                if study and study.patient_id != patient.id:
                    errors += 1
                    continue

                if not study:
                    modality_str = imedig_study.get('modalities_in_study', '') or imedig_study.get('modality', '') or 'OT'
                    try:
                        modality_enum = Modality(modality_str)
                    except ValueError:
                        modality_enum = Modality.OT

                    study = Study(
                        accession_number=accession_number or f"IMEDIG-{uuid4().hex[:8]}",
                        patient_id=patient.id,
                        author_id=system_user_id,
                        study_instance_uid=study_instance_uid,
                        modality=modality_enum,
                        study_description=imedig_study.get('study_description', ''),
                        referring_physician=imedig_study.get('referring_physician', ''),
                        study_date=datetime.strptime(imedig_study['study_date'], '%Y%m%d') if imedig_study.get('study_date') else None,
                        study_time=imedig_study.get('study_time', ''),
                        status=StudyStatus.RECIBIDO,
                    )
                    db.add(study)
                    created += 1
                    batch_uids.add(study_instance_uid)
                else:
                    study.patient_id = patient.id
                    study.study_description = imedig_study.get('study_description', '') or study.study_description
                    if study.status != StudyStatus.APROBADO:
                        study.referring_physician = imedig_study.get('referring_physician', '') or study.referring_physician
                    study.study_date = datetime.strptime(imedig_study['study_date'], '%Y%m%d') if imedig_study.get('study_date') else study.study_date
                    study.study_time = imedig_study.get('study_time', '') or study.study_time
                    updated += 1

            except Exception as e:
                logger.error(f"Error syncing IMEDIG study {imedig_study.get('study_instance_uid', 'unknown')}: {e}")
                errors += 1

        db.commit()
        return {
            "message": "IMEDIG sync completed",
            "studies_processed": len(studies),
            "created": created,
            "updated": updated,
            "errors": errors,
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()