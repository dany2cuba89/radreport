from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import asyncio
import time
from sqlalchemy import select

from app.api.v1 import (
    auth, patients, studies, templates,
    hl7, sync, users, dicom, audit,
    licenses, system_config, notifications,
    search, backup,
)
from app.config import get_settings
from app.database import init_db, close_db
from app.auth import get_password_hash, get_sync_system_user
from app.services.mwl_scp import start_mwl_scp, stop_mwl_scp
from app.services.license import get_license_manager, init_system_configs

settings = get_settings()

_mwl_started = False
_realtime_sync_task = None
_imedig_sync_task = None
_xavia_full_sync_task = None
_imedig_full_sync_task = None

# Rate limiting storage (in-memory for simplicity, use Redis in production)
_rate_limit_storage: dict = {}

def check_rate_limit(key: str, max_requests: int, window_seconds: int) -> bool:
    """Simple in-memory rate limiting. Returns True if allowed, False if limited."""
    now = time.time()
    if key not in _rate_limit_storage:
        _rate_limit_storage[key] = []
    
    # Clean old entries
    _rate_limit_storage[key] = [ts for ts in _rate_limit_storage[key] if now - ts < window_seconds]
    
    if len(_rate_limit_storage[key]) >= max_requests:
        return False
    
    _rate_limit_storage[key].append(now)
    return True

def is_public_endpoint(path: str) -> bool:
    """Check if path is a public endpoint that doesn't require license."""
    public_paths = [
        "/health", "/", "/docs", "/redoc", "/openapi.json",
        "/api/v1/auth/login", "/api/v1/auth/refresh",
        "/api/v1/licenses/status", "/api/v1/licenses/validate-key",
        "/api/v1/licenses/public-key",
    ]
    return any(path.startswith(p) for p in public_paths)


async def realtime_sync_worker():
    """Background worker for real-time XAVIA sync."""
    from datetime import datetime, timedelta
    from app.services.xavia_dicom import get_xavia_client
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality, User, UserRole
    from uuid import uuid4
    import logging

    logger = logging.getLogger("xavia_realtime_sync")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    def sync_all_studies():
        """Full historical sync - chunked by month to bypass PACS query limits."""
        from datetime import datetime
        current_year = datetime.now().year
        current_month = datetime.now().month
        
        for year in range(2020, current_year + 1):
            for month in range(1, 13):
                if year == current_year and month > current_month:
                    break
                start_date = f"{year}{month:02d}01"
                if month == 12:
                    end_date = f"{year}1231"
                else:
                    end_date = f"{year}{month+1:02d}01"
                
                _sync_studies(start_date=start_date, end_date=end_date, max_results=10000, log_prefix=f"Full sync {year}-{month:02d}")

    def sync_recent_hours(hours_back: int = 2, last_accession: str | None = None):
        end_date = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(hours=hours_back)).strftime('%Y%m%d')
        return _sync_studies(start_date=start_date, end_date=end_date, max_results=5000, log_prefix="Polling", last_accession=last_accession)

    def _sync_studies(start_date: str, end_date: str, max_results: int, log_prefix: str, last_accession: str | None = None):
        client = get_xavia_client()

        logger.info(f"{log_prefix} XAVIA: {start_date} to {end_date}")

        try:
            studies = client.find_studies_by_date_range(
                study_date_from=start_date,
                study_date_to=end_date,
                max_results=max_results,
            )
        except Exception as e:
            logger.error(f"XAVIA query failed: {e}")
            return last_accession

        if not studies:
            logger.info("No studies returned")
            return last_accession

        real_studies = [s for s in studies if not s['patient_name'].startswith('PhilipsService')]
        if not real_studies:
            logger.info("No real studies (only PhilipsService)")
            return last_accession

        logger.info(f"Found {len(real_studies)} real studies")

        db = SessionLocal()
        try:
            # Get system user for sync operations
            system_user = None
            try:
                from app.auth import get_sync_system_user
                system_user = db.execute(
                    select(User).where(User.username == get_settings().sync_system_username)
                ).scalar_one_or_none()
                if not system_user:
                    system_user = User(
                        username=get_settings().sync_system_username,
                        full_name="System Sync User",
                        role=UserRole.TECNICO,
                        hashed_password=get_password_hash(""),
                        is_active=True,
                        email="system@radreport.local",
                    )
                    db.add(system_user)
                    db.commit()
                    db.refresh(system_user)
            except Exception as e:
                logger.error(f"Failed to get/create system sync user: {e}")
                # Fallback: try to find any admin user
                system_user = db.execute(
                    select(User).where(User.role == UserRole.ADMIN)
                ).scalar_one_or_none()
                if not system_user:
                    raise RuntimeError("No system user or admin user available for sync operations")
            system_user_id = system_user.id

            created = 0
            updated = 0
            batch_uids = set()

            for xavia_study in real_studies:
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
                            mrn=patient_id_dicom or f'XAVIA-{uuid4().hex[:8]}',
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
                        continue

                    study = None
                    if accession_number:
                        study = db.query(Study).filter(Study.accession_number == accession_number).first()
                    if not study and study_instance_uid:
                        study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                    if study and study.patient_id != patient.id:
                        continue

                    if not study:
                        modality_str = xavia_study.get('modalities_in_study', '') or xavia_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT

                        study = Study(
                            accession_number=accession_number or f'XAVIA-{uuid4().hex[:8]}',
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
                    logger.error(f"Error processing study: {e}")
                    db.rollback()

            db.commit()
            logger.info(f"Sync done: +{created} new, ~{updated} updated")
            # Return the latest accession number synced
            if real_studies:
                # Sort by study date/time and get the latest accession
                latest = max(real_studies, key=lambda s: (s.get('study_date', ''), s.get('study_time', '')))
                return latest.get('accession_number', last_accession)
            return last_accession

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            db.rollback()
            return last_accession
        finally:
            db.close()

    # Poll every 15 seconds - incremental only (near real-time)
    last_synced_accession = None
    while True:
        try:
            await asyncio.sleep(15)
            # Pass last synced accession to only get newer studies
            last_synced_accession = await asyncio.to_thread(sync_recent_hours, 2, last_synced_accession)
        except asyncio.CancelledError:
            logger.info("Real-time sync worker cancelled")
            break
        except Exception as e:
            logger.error(f"Real-time sync loop error: {e}")


async def run_xavia_full_sync():
    """Run XAVIA full historical sync in background (non-blocking)."""
    from datetime import datetime, timedelta
    from app.services.xavia_dicom import get_xavia_client
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality, User, UserRole
    from uuid import uuid4
    import logging

    logger = logging.getLogger("xavia_full_sync")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    def _sync_studies(start_date: str, end_date: str, max_results: int, log_prefix: str, last_accession: str | None = None):
        client = get_xavia_client()

        logger.info(f"{log_prefix}: {start_date} to {end_date}")

        try:
            studies = client.find_studies_by_date_range(
                study_date_from=start_date,
                study_date_to=end_date,
                max_results=max_results,
            )
        except Exception as e:
            logger.error(f"XAVIA query failed: {e}")
            return

        if not studies:
            logger.info("No studies returned")
            return

        real_studies = [s for s in studies if not s['patient_name'].startswith('PhilipsService')]
        if not real_studies:
            logger.info("No real studies (only PhilipsService)")
            return

        logger.info(f"Found {len(real_studies)} real studies")

        db = SessionLocal()
        try:
            system_user = None
            try:
                system_user = db.execute(
                    select(User).where(User.username == get_settings().sync_system_username)
                ).scalar_one_or_none()
                if not system_user:
                    system_user = User(
                        username=get_settings().sync_system_username,
                        full_name="System Sync User",
                        role=UserRole.TECNICO,
                        hashed_password=get_password_hash(""),
                        is_active=True,
                        email="system@radreport.local",
                    )
                    db.add(system_user)
                    db.commit()
                    db.refresh(system_user)
            except Exception as e:
                logger.error(f"Failed to get/create system sync user: {e}")
                system_user = db.execute(
                    select(User).where(User.role == UserRole.ADMIN)
                ).scalar_one_or_none()
                if not system_user:
                    raise RuntimeError("No system user or admin user available for sync operations")
            system_user_id = system_user.id

            created = 0
            updated = 0
            batch_uids = set()

            for xavia_study in real_studies:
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
                            mrn=patient_id_dicom or f'XAVIA-{uuid4().hex[:8]}',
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
                        continue

                    study = None
                    if accession_number:
                        study = db.query(Study).filter(Study.accession_number == accession_number).first()
                    if not study and study_instance_uid:
                        study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                    if study and study.patient_id != patient.id:
                        continue

                    if not study:
                        modality_str = xavia_study.get('modalities_in_study', '') or xavia_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT

                        study = Study(
                            accession_number=accession_number or f'XAVIA-{uuid4().hex[:8]}',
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
                        modality_str = xavia_study.get('modalities_in_study', '') or xavia_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT
                        study.modality = modality_enum
                        study.study_description = xavia_study.get('study_description', '') or study.study_description
                        if study.status != StudyStatus.APROBADO:
                            study.referring_physician = xavia_study.get('referring_physician', '') or study.referring_physician
                        study.study_date = datetime.strptime(xavia_study['study_date'], '%Y%m%d') if xavia_study.get('study_date') else study.study_date
                        study.study_time = xavia_study.get('study_time', '') or study.study_time
                        updated += 1

                except Exception as e:
                    logger.error(f"Error processing study: {e}")
                    db.rollback()

            db.commit()
            logger.info(f"Sync done: +{created} new, ~{updated} updated")
            # Return the latest accession number synced
            if studies:
                # Sort by study date/time and get the latest accession
                latest = max(studies, key=lambda s: (s.get('study_date', ''), s.get('study_time', '')))
                return latest.get('accession_number', last_accession)
            return last_accession

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            db.rollback()
            return last_accession
        finally:
            db.close()

    current_year = datetime.now().year
    current_month = datetime.now().month
    
    for year in range(2020, current_year + 1):
        for month in range(1, 13):
            if year == current_year and month > current_month:
                break
            start_date = f"{year}{month:02d}01"
            if month == 12:
                end_date = f"{year}1231"
            else:
                end_date = f"{year}{month+1:02d}01"
            
            _sync_studies(start_date=start_date, end_date=end_date, max_results=10000, log_prefix=f"Full sync {year}-{month:02d}")
    logger.info("XAVIA full historical sync completed")


async def run_imedig_full_sync():
    """Run IMEDIG full historical sync in background (non-blocking)."""
    from datetime import datetime, timedelta
    from app.services.imedig_dicom import get_imedig_client
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality, User, UserRole
    from uuid import uuid4
    import logging

    logger = logging.getLogger("imedig_full_sync")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    def _sync_studies(start_date: str, end_date: str, max_results: int, log_prefix: str, last_accession: str | None = None):
        client = get_imedig_client()

        logger.info(f"{log_prefix}: {start_date} to {end_date}")

        try:
            studies = client.find_studies_by_date_range(
                study_date_from=start_date,
                study_date_to=end_date,
                max_results=max_results,
            )
        except Exception as e:
            logger.error(f"IMEDIG query failed: {e}")
            return last_accession

        if not studies:
            logger.info("No studies returned")
            return last_accession

        logger.info(f"Found {len(studies)} studies")

        db = SessionLocal()
        try:
            system_user = None
            try:
                system_user = db.execute(
                    select(User).where(User.username == get_settings().sync_system_username)
                ).scalar_one_or_none()
                if not system_user:
                    system_user = User(
                        username=get_settings().sync_system_username,
                        full_name="System Sync User",
                        role=UserRole.TECNICO,
                        hashed_password=get_password_hash(""),
                        is_active=True,
                        email="system@radreport.local",
                    )
                    db.add(system_user)
                    db.commit()
                    db.refresh(system_user)
            except Exception as e:
                logger.error(f"Failed to get/create system sync user: {e}")
                system_user = db.execute(
                    select(User).where(User.role == UserRole.ADMIN)
                ).scalar_one_or_none()
                if not system_user:
                    raise RuntimeError("No system user or admin user available for sync operations")
            system_user_id = system_user.id

            created = 0
            updated = 0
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
                            mrn=patient_id_dicom or f'IMEDIG-{uuid4().hex[:8]}',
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
                        continue

                    study = None
                    if accession_number:
                        study = db.query(Study).filter(Study.accession_number == accession_number).first()
                    if not study and study_instance_uid:
                        study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                    if study and study.patient_id != patient.id:
                        continue

                    if not study:
                        modality_str = imedig_study.get('modalities_in_study', '') or imedig_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT

                        study = Study(
                            accession_number=accession_number or f'IMEDIG-{uuid4().hex[:8]}',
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
                        modality_str = imedig_study.get('modalities_in_study', '') or imedig_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT
                        study.modality = modality_enum
                        study.study_description = imedig_study.get('study_description', '') or study.study_description
                        if study.status != StudyStatus.APROBADO:
                            study.referring_physician = imedig_study.get('referring_physician', '') or study.referring_physician
                        study.study_date = datetime.strptime(imedig_study['study_date'], '%Y%m%d') if imedig_study.get('study_date') else study.study_date
                        study.study_time = imedig_study.get('study_time', '') or study.study_time
                        updated += 1

                except Exception as e:
                    logger.error(f"Error processing study: {e}")
                    db.rollback()

            db.commit()
            logger.info(f"Sync done: +{created} new, ~{updated} updated")
            # Return the latest accession number synced
            if studies:
                # Sort by study date/time and get the latest accession
                latest = max(studies, key=lambda s: (s.get('study_date', ''), s.get('study_time', '')))
                return latest.get('accession_number', last_accession)
            return last_accession

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            db.rollback()
            return last_accession
        finally:
            db.close()

    current_year = datetime.now().year
    current_month = datetime.now().month
    
    for year in range(2020, current_year + 1):
        for month in range(1, 13):
            if year == current_year and month > current_month:
                break
            start_date = f"{year}{month:02d}01"
            if month == 12:
                end_date = f"{year}1231"
            else:
                end_date = f"{year}{month+1:02d}01"
            
            _sync_studies(start_date=start_date, end_date=end_date, max_results=10000, log_prefix=f"Full sync IMEDIG {year}-{month:02d}")
    logger.info("IMEDIG full historical sync completed")


def run_xavia_full_sync_sync():
    """Run XAVIA full historical sync in background thread (synchronous)."""
    from datetime import datetime
    from app.services.xavia_dicom import get_xavia_client
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality, User, UserRole
    from uuid import uuid4
    import logging

    logger = logging.getLogger("xavia_full_sync")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    def _sync_studies(start_date: str, end_date: str, max_results: int, log_prefix: str, last_accession: str | None = None):
        client = get_xavia_client()

        logger.info(f"{log_prefix}: {start_date} to {end_date}")

        try:
            studies = client.find_studies_by_date_range(
                study_date_from=start_date,
                study_date_to=end_date,
                max_results=max_results,
            )
        except Exception as e:
            logger.error(f"XAVIA query failed: {e}")
            return

        if not studies:
            logger.info("No studies returned")
            return

        real_studies = [s for s in studies if not s['patient_name'].startswith('PhilipsService')]
        if not real_studies:
            logger.info("No real studies (only PhilipsService)")
            return

        logger.info(f"Found {len(real_studies)} real studies")

        db = SessionLocal()
        try:
            system_user = None
            try:
                from app.auth import get_settings, get_sync_system_user
                system_user = db.execute(
                    select(User).where(User.username == get_settings().sync_system_username)
                ).scalar_one_or_none()
                if not system_user:
                    system_user = User(
                        username=get_settings().sync_system_username,
                        full_name="System Sync User",
                        role=UserRole.TECNICO,
                        hashed_password=get_password_hash(""),
                        is_active=True,
                        email="system@radreport.local",
                    )
                    db.add(system_user)
                    db.commit()
                    db.refresh(system_user)
            except Exception as e:
                logger.error(f"Failed to get/create system sync user: {e}")
                system_user = db.execute(
                    select(User).where(User.role == UserRole.ADMIN)
                ).scalar_one_or_none()
                if not system_user:
                    raise RuntimeError("No system user or admin user available for sync operations")
            system_user_id = system_user.id

            created = 0
            updated = 0
            batch_uids = set()

            for xavia_study in real_studies:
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
                            mrn=patient_id_dicom or f'XAVIA-{uuid4().hex[:8]}',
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
                        continue

                    study = None
                    if accession_number:
                        study = db.query(Study).filter(Study.accession_number == accession_number).first()
                    if not study and study_instance_uid:
                        study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                    if study and study.patient_id != patient.id:
                        continue

                    if not study:
                        modality_str = xavia_study.get('modalities_in_study', '') or xavia_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT

                        study = Study(
                            accession_number=accession_number or f'XAVIA-{uuid4().hex[:8]}',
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
                        modality_str = xavia_study.get('modalities_in_study', '') or xavia_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT
                        study.modality = modality_enum
                        study.study_description = xavia_study.get('study_description', '') or study.study_description
                        if study.status != StudyStatus.APROBADO:
                            study.referring_physician = xavia_study.get('referring_physician', '') or study.referring_physician
                        study.study_date = datetime.strptime(xavia_study['study_date'], '%Y%m%d') if xavia_study.get('study_date') else study.study_date
                        study.study_time = xavia_study.get('study_time', '') or study.study_time
                        updated += 1

                except Exception as e:
                    logger.error(f"Error processing study: {e}")
                    db.rollback()

            db.commit()
            logger.info(f"Sync done: +{created} new, ~{updated} updated")
            # Return the latest accession number synced
            if studies:
                # Sort by study date/time and get the latest accession
                latest = max(studies, key=lambda s: (s.get('study_date', ''), s.get('study_time', '')))
                return latest.get('accession_number', last_accession)
            return last_accession

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            db.rollback()
            return last_accession
        finally:
            db.close()

    current_year = datetime.now().year
    current_month = datetime.now().month
    
    for year in range(2020, current_year + 1):
        for month in range(1, 13):
            if year == current_year and month > current_month:
                break
            start_date = f"{year}{month:02d}01"
            if month == 12:
                end_date = f"{year}1231"
            else:
                end_date = f"{year}{month+1:02d}01"
            
            _sync_studies(start_date=start_date, end_date=end_date, max_results=10000, log_prefix=f"Full sync {year}-{month:02d}")
    logger.info("XAVIA full historical sync completed")


def run_imedig_full_sync_sync():
    """Run IMEDIG full historical sync in background thread (synchronous)."""
    from datetime import datetime
    from app.services.imedig_dicom import get_imedig_client
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality, User, UserRole
    from uuid import uuid4
    import logging

    logger = logging.getLogger("imedig_full_sync")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    def _sync_studies(start_date: str, end_date: str, max_results: int, log_prefix: str, last_accession: str | None = None):
        client = get_imedig_client()

        logger.info(f"{log_prefix}: {start_date} to {end_date}")

        try:
            studies = client.find_studies_by_date_range(
                study_date_from=start_date,
                study_date_to=end_date,
                max_results=max_results,
            )
        except Exception as e:
            logger.error(f"IMEDIG query failed: {e}")
            return last_accession

        if not studies:
            logger.info("No studies returned")
            return last_accession

        logger.info(f"Found {len(studies)} studies")

        db = SessionLocal()
        try:
            system_user = None
            try:
                from app.auth import get_settings, get_sync_system_user
                system_user = db.execute(
                    select(User).where(User.username == get_settings().sync_system_username)
                ).scalar_one_or_none()
                if not system_user:
                    system_user = User(
                        username=get_settings().sync_system_username,
                        full_name="System Sync User",
                        role=UserRole.TECNICO,
                        hashed_password=get_password_hash(""),
                        is_active=True,
                        email="system@radreport.local",
                    )
                    db.add(system_user)
                    db.commit()
                    db.refresh(system_user)
            except Exception as e:
                logger.error(f"Failed to get/create system sync user: {e}")
                system_user = db.execute(
                    select(User).where(User.role == UserRole.ADMIN)
                ).scalar_one_or_none()
                if not system_user:
                    raise RuntimeError("No system user or admin user available for sync operations")
            system_user_id = system_user.id

            created = 0
            updated = 0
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
                            mrn=patient_id_dicom or f'IMEDIG-{uuid4().hex[:8]}',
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
                        continue

                    study = None
                    if accession_number:
                        study = db.query(Study).filter(Study.accession_number == accession_number).first()
                    if not study and study_instance_uid:
                        study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                    if study and study.patient_id != patient.id:
                        continue

                    if not study:
                        modality_str = imedig_study.get('modalities_in_study', '') or imedig_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT

                        study = Study(
                            accession_number=accession_number or f'IMEDIG-{uuid4().hex[:8]}',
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
                        modality_str = imedig_study.get('modalities_in_study', '') or imedig_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT
                        study.modality = modality_enum
                        study.study_description = imedig_study.get('study_description', '') or study.study_description
                        if study.status != StudyStatus.APROBADO:
                            study.referring_physician = imedig_study.get('referring_physician', '') or study.referring_physician
                        study.study_date = datetime.strptime(imedig_study['study_date'], '%Y%m%d') if imedig_study.get('study_date') else study.study_date
                        study.study_time = imedig_study.get('study_time', '') or imedig_study.get('study_time', '')
                        updated += 1

                except Exception as e:
                    logger.error(f"Error processing study: {e}")
                    db.rollback()

            db.commit()
            logger.info(f"Sync done: +{created} new, ~{updated} updated")
            # Return the latest accession number synced
            if studies:
                # Sort by study date/time and get the latest accession
                latest = max(studies, key=lambda s: (s.get('study_date', ''), s.get('study_time', '')))
                return latest.get('accession_number', last_accession)
            return last_accession

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            db.rollback()
            return last_accession
        finally:
            db.close()

    current_year = datetime.now().year
    current_month = datetime.now().month
    
    for year in range(2020, current_year + 1):
        for month in range(1, 13):
            if year == current_year and month > current_month:
                break
            start_date = f"{year}{month:02d}01"
            if month == 12:
                end_date = f"{year}1231"
            else:
                end_date = f"{year}{month+1:02d}01"
            
            _sync_studies(start_date=start_date, end_date=end_date, max_results=10000, log_prefix=f"Full sync IMEDIG {year}-{month:02d}")
    logger.info("IMEDIG full historical sync completed")


async def imedig_realtime_sync_worker():
    """Background worker for real-time IMEDIG sync."""
    from datetime import datetime, timedelta
    from app.services.imedig_dicom import get_imedig_client
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality, User, UserRole
    from uuid import uuid4
    import logging

    logger = logging.getLogger("imedig_realtime_sync")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    def sync_all_studies():
        """Full historical sync - chunked by month to bypass PACS query limits."""
        from datetime import datetime
        current_year = datetime.now().year
        current_month = datetime.now().month
        
        for year in range(2020, current_year + 1):
            for month in range(1, 13):
                if year == current_year and month > current_month:
                    break
                start_date = f"{year}{month:02d}01"
                if month == 12:
                    end_date = f"{year}1231"
                else:
                    end_date = f"{year}{month+1:02d}01"
                
                _sync_studies(start_date=start_date, end_date=end_date, max_results=10000, log_prefix=f"Full sync IMEDIG {year}-{month:02d}")

    def sync_recent_hours(hours_back: int = 2, last_accession: str | None = None):
        end_date = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(hours=hours_back)).strftime('%Y%m%d')
        return _sync_studies(start_date=start_date, end_date=end_date, max_results=5000, log_prefix="Polling IMEDIG", last_accession=last_accession)

    def _sync_studies(start_date: str, end_date: str, max_results: int, log_prefix: str, last_accession: str | None = None):
        client = get_imedig_client()

        logger.info(f"{log_prefix}: {start_date} to {end_date}")

        try:
            studies = client.find_studies_by_date_range(
                study_date_from=start_date,
                study_date_to=end_date,
                max_results=max_results,
            )
        except Exception as e:
            logger.error(f"IMEDIG query failed: {e}")
            return last_accession

        if not studies:
            logger.info("No studies returned")
            return last_accession

        logger.info(f"Found {len(studies)} studies")

        db = SessionLocal()
        try:
            # Get system user for sync operations
            system_user = None
            try:
                from app.auth import get_sync_system_user
                system_user = db.execute(
                    select(User).where(User.username == get_settings().sync_system_username)
                ).scalar_one_or_none()
                if not system_user:
                    system_user = User(
                        username=get_settings().sync_system_username,
                        full_name="System Sync User",
                        role=UserRole.TECNICO,
                        hashed_password=get_password_hash(""),
                        is_active=True,
                        email="system@radreport.local",
                    )
                    db.add(system_user)
                    db.commit()
                    db.refresh(system_user)
            except Exception as e:
                logger.error(f"Failed to get/create system sync user: {e}")
                system_user = db.execute(
                    select(User).where(User.role == UserRole.ADMIN)
                ).scalar_one_or_none()
                if not system_user:
                    raise RuntimeError("No system user or admin user available for sync operations")
            system_user_id = system_user.id

            created = 0
            updated = 0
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
                            mrn=patient_id_dicom or f'IMEDIG-{uuid4().hex[:8]}',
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
                        continue

                    study = None
                    if accession_number:
                        study = db.query(Study).filter(Study.accession_number == accession_number).first()
                    if not study and study_instance_uid:
                        study = db.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()

                    if study and study.patient_id != patient.id:
                        continue

                    if not study:
                        modality_str = imedig_study.get('modalities_in_study', '') or imedig_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT

                        study = Study(
                            accession_number=accession_number or f'IMEDIG-{uuid4().hex[:8]}',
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
                        modality_str = imedig_study.get('modalities_in_study', '') or imedig_study.get('modality', '') or 'OT'
                        try:
                            modality_enum = Modality(modality_str)
                        except ValueError:
                            modality_enum = Modality.OT
                        study.modality = modality_enum
                        study.study_description = imedig_study.get('study_description', '') or study.study_description
                        if study.status != StudyStatus.APROBADO:
                            study.referring_physician = imedig_study.get('referring_physician', '') or study.referring_physician
                        study.study_date = datetime.strptime(imedig_study['study_date'], '%Y%m%d') if imedig_study.get('study_date') else study.study_date
                        study.study_time = imedig_study.get('study_time', '') or study.study_time
                        updated += 1

                except Exception as e:
                    logger.error(f"Error processing study: {e}")
                    db.rollback()

            db.commit()
            logger.info(f"Sync done: +{created} new, ~{updated} updated")
            # Return the latest accession number synced
            if studies:
                # Sort by study date/time and get the latest accession
                latest = max(studies, key=lambda s: (s.get('study_date', ''), s.get('study_time', '')))
                return latest.get('accession_number', last_accession)
            return last_accession

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            db.rollback()
            return last_accession
        finally:
            db.close()

    # Poll every 15 seconds - incremental only (near real-time)
    last_synced_accession = None
    while True:
        try:
            await asyncio.sleep(15)
            # Pass last synced accession to only get newer studies
            last_synced_accession = await asyncio.to_thread(sync_recent_hours, 2, last_synced_accession)
        except asyncio.CancelledError:
            logger.info("IMEDIG real-time sync worker cancelled")
            break
        except Exception as e:
            logger.error(f"IMEDIG real-time sync loop error: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _mwl_started, _realtime_sync_task, _imedig_sync_task, _xavia_full_sync_task, _imedig_full_sync_task
    await init_db()

    # Initialize system configurations (XAVIA, IMEDIG, HL7, DICOM, etc.)
    try:
        init_system_configs()
        print("System configurations initialized")
    except Exception as e:
        print(f"Failed to init system configs: {e}")

    # Validate license on startup
    try:
        license_manager = get_license_manager()
        license_status = license_manager.check_license_validity()
        if not license_status["valid"]:
            print(f"⚠️  LICENCIA: {license_status['message']}")
            print(f"   Hospital: {license_status.get('hospital_name', 'N/A')}")
            print(f"   Días restantes: {license_status.get('days_remaining', 0)}")
            if license_status.get('expires_at'):
                print(f"   Expira: {license_status['expires_at']}")
        else:
            print(f"✅ LICENCIA VÁLIDA - {license_status['hospital_name']} ({license_status['days_remaining']} días restantes)")
    except Exception as e:
        print(f"⚠️  Error validando licencia: {e}")

    # Start MWL SCP if configured (non-blocking, runs in background thread)
    if settings.mwl_enabled:
        try:
            start_mwl_scp(
                ae_title=settings.mwl_ae_title,
                port=settings.mwl_port,
                bind_address=settings.mwl_bind_address,
                allowed_ae_titles=settings.mwl_allowed_ae_titles,
            )
            _mwl_started = True
            print(f"MWL SCP started on {settings.mwl_bind_address}:{settings.mwl_port} (AE: {settings.mwl_ae_title})")
        except Exception as e:
            print(f"Failed to start MWL SCP: {e}")

    # Start XAVIA real-time sync worker
    try:
        _realtime_sync_task = asyncio.create_task(realtime_sync_worker())
        print("XAVIA real-time sync worker started (polling every 15s)")
    except Exception as e:
        print(f"Failed to start XAVIA real-time sync: {e}")

    # Start IMEDIG real-time sync worker
    try:
        _imedig_sync_task = asyncio.create_task(imedig_realtime_sync_worker())
        print("IMEDIG real-time sync worker started (polling every 15s)")
    except Exception as e:
        print(f"Failed to start IMEDIG real-time sync: {e}")

    # Start full historical sync in background only when explicitly enabled.
    # Running a complete history sync on every startup saturates CPU/SQLite and
    # can starve the API (login included). Enable with FULL_SYNC_ON_STARTUP=true.
    if settings.full_sync_on_startup:
        try:
            loop = asyncio.get_event_loop()
            _xavia_full_sync_task = loop.run_in_executor(None, run_xavia_full_sync_sync)
            _imedig_full_sync_task = loop.run_in_executor(None, run_imedig_full_sync_sync)
            print("Full historical sync started in background thread pool (XAVIA + IMEDIG)")
        except Exception as e:
            print(f"Failed to start full historical sync: {e}")

    yield

    # Stop MWL SCP on shutdown
    if _mwl_started:
        stop_mwl_scp()
        print("MWL SCP stopped")

    # Stop XAVIA real-time sync worker
    if _realtime_sync_task:
        _realtime_sync_task.cancel()
        try:
            await _realtime_sync_task
        except asyncio.CancelledError:
            pass
        print("XAVIA real-time sync worker stopped")

    # Stop IMEDIG real-time sync worker
    if _imedig_sync_task:
        _imedig_sync_task.cancel()
        try:
            await _imedig_sync_task
        except asyncio.CancelledError:
            pass
        print("IMEDIG real-time sync worker stopped")

    # Stop XAVIA full sync worker
    if _xavia_full_sync_task:
        _xavia_full_sync_task.cancel()
        try:
            await _xavia_full_sync_task
        except asyncio.CancelledError:
            pass
        print("XAVIA full sync worker stopped")

    # Stop IMEDIG full sync worker
    if _imedig_full_sync_task:
        _imedig_full_sync_task.cancel()
        try:
            await _imedig_full_sync_task
        except asyncio.CancelledError:
            pass
        print("IMEDIG full sync worker stopped")

    await close_db()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Sistema de Reporting Radiológico - Offline-first, HL7/DICOM ready",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_origin_regex=settings.cors_allow_origin_regex if hasattr(settings, 'cors_allow_origin_regex') else None,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allowed_methods,
    allow_headers=settings.cors_allowed_headers,
)

# Rate limiting middleware for auth endpoints
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    path = request.url.path
    
    # Rate limit auth endpoints (never count CORS preflight requests)
    if request.method != "OPTIONS" and (path.startswith("/api/v1/auth/login") or path.startswith("/api/v1/auth/refresh")):
        client_ip = request.client.host if request.client else "unknown"
        rate_key = f"auth:{client_ip}:{path}"
        if not check_rate_limit(rate_key, settings.rate_limit_auth_requests, settings.rate_limit_auth_period):
            return JSONResponse(
                status_code=429,
                content={"detail": "Demasiadas solicitudes. Intente de nuevo más tarde."},
                headers={"Retry-After": str(settings.rate_limit_auth_period)}
            )
    
    return await call_next(request)

# License validation middleware (skip for health, docs, auth, license endpoints)
@app.middleware("http")
async def license_check_middleware(request: Request, call_next):
    # Skip license check for public endpoints
    path = request.url.path
    if is_public_endpoint(path):
        return await call_next(request)

    # Skip for static files
    if path.startswith("/static") or path.startswith("/assets"):
        return await call_next(request)

    # Check license for API endpoints (skip in debug mode)
    if settings.debug:
        return await call_next(request)
    if path.startswith("/api/v1/"):
        license_manager = get_license_manager()
        license_status = license_manager.get_cached_license_status()
        if not license_status["valid"]:
            # Allow license management endpoints for admin
            if path.startswith("/api/v1/licenses") or path.startswith("/api/v1/system-config"):
                pass  # Allow through to let endpoint handle auth
            else:
                return JSONResponse(
                    status_code=403,
                    content={
                        "detail": "Licencia inválida o expirada",
                        "license_status": license_status,
                    }
                )

    return await call_next(request)


# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(patients.router, prefix="/api/v1/patients", tags=["patients"])
app.include_router(studies.router, prefix="/api/v1/studies", tags=["studies"])
app.include_router(templates.router, prefix="/api/v1/templates", tags=["templates"])
app.include_router(hl7.router, prefix="/api/v1/hl7", tags=["hl7"])
app.include_router(sync.router, prefix="/api/v1/sync", tags=["sync"])
app.include_router(dicom.router, prefix="/api/v1/dicom", tags=["dicom"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])
app.include_router(licenses.router, prefix="/api/v1", tags=["licenses"])
app.include_router(system_config.router, prefix="/api/v1", tags=["system-config"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])
app.include_router(search.router, prefix="/api/v1/search", tags=["search"])
app.include_router(backup.router, prefix="/api/v1/backup", tags=["backup"])

# Health check
@app.get("/health")
async def health_check():
    license_manager = get_license_manager()
    license_status = license_manager.get_cached_license_status()
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "license": license_status,
    }


@app.get("/")
async def root():
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
    }