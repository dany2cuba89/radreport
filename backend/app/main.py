from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio

from app.api.v1 import (
    auth, patients, studies, templates, signatures,
    hl7, stt, sync, users, dicom, audit
)
from app.config import get_settings
from app.database import init_db, close_db
from app.services.mwl_scp import start_mwl_scp, stop_mwl_scp

settings = get_settings()

_mwl_started = False
_realtime_sync_task = None


async def realtime_sync_worker():
    """Background worker for real-time XAVIA sync."""
    from datetime import datetime, timedelta
    from app.services.xavia_dicom import get_xavia_client
    from app.database import SessionLocal
    from app.models import Study, Patient, StudyStatus, Modality
    from uuid import uuid4
    import logging

    logger = logging.getLogger("xavia_realtime_sync")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    def sync_recent_hours(hours_back: int = 24):
        client = get_xavia_client()
        end_date = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(hours=hours_back)).strftime('%Y%m%d')

        logger.info(f"Polling XAVIA: {start_date} to {end_date}")

        try:
            studies = client.find_studies_by_date_range(
                study_date_from=start_date,
                study_date_to=end_date,
                max_results=5000,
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
                            author_id='3bbaaf73-d0d7-4be6-ad8e-7bf9fdf70cf5',
                            study_instance_uid=study_instance_uid,
                            modality=modality_enum,
                            study_description=xavia_study.get('study_description', ''),
                            referring_physician=xavia_study.get('referring_physician', ''),
                            study_date=datetime.strptime(xavia_study['study_date'], '%Y%m%d') if xavia_study.get('study_date') else None,
                            study_time=xavia_study.get('study_time', ''),
                            status=StudyStatus.BORRADOR,
                        )
                        db.add(study)
                        created += 1
                        batch_uids.add(study_instance_uid)
                    else:
                        study.patient_id = patient.id
                        study.study_description = xavia_study.get('study_description', '') or study.study_description
                        study.referring_physician = xavia_study.get('referring_physician', '') or study.referring_physician
                        study.study_date = datetime.strptime(xavia_study['study_date'], '%Y%m%d') if xavia_study.get('study_date') else study.study_date
                        study.study_time = xavia_study.get('study_time', '') or study.study_time
                        updated += 1

                except Exception as e:
                    logger.error(f"Error processing study: {e}")
                    db.rollback()

            db.commit()
            logger.info(f"Sync done: +{created} new, ~{updated} updated")

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            db.rollback()
        finally:
            db.close()

    # Initial sync
    sync_recent_hours(24)

    # Poll every 60 seconds
    while True:
        try:
            await asyncio.sleep(60)
            sync_recent_hours(2)  # Last 2 hours on each poll
        except asyncio.CancelledError:
            logger.info("Real-time sync worker cancelled")
            break
        except Exception as e:
            logger.error(f"Real-time sync loop error: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _mwl_started, _realtime_sync_task
    await init_db()

    # Start MWL SCP if configured (non-blocking, runs in background thread)
    if settings.mwl_enabled:
        try:
            start_mwl_scp(
                ae_title=settings.mwl_ae_title,
                port=settings.mwl_port,
                bind_address=settings.mwl_bind_address,
            )
            _mwl_started = True
            print(f"MWL SCP started on {settings.mwl_bind_address}:{settings.mwl_port} (AE: {settings.mwl_ae_title})")
        except Exception as e:
            print(f"Failed to start MWL SCP: {e}")

    # Start XAVIA real-time sync worker
    try:
        _realtime_sync_task = asyncio.create_task(realtime_sync_worker())
        print("XAVIA real-time sync worker started (polling every 60s)")
    except Exception as e:
        print(f"Failed to start XAVIA real-time sync: {e}")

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

    await close_db()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Sistema de Reporting Radiológico - Offline-first, HL7/DICOM ready, Firma digital",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(patients.router, prefix="/api/v1/patients", tags=["patients"])
app.include_router(studies.router, prefix="/api/v1/studies", tags=["studies"])
app.include_router(templates.router, prefix="/api/v1/templates", tags=["templates"])
app.include_router(signatures.router, prefix="/api/v1/signatures", tags=["signatures"])
app.include_router(hl7.router, prefix="/api/v1/hl7", tags=["hl7"])
app.include_router(stt.router, prefix="/api/v1/stt", tags=["stt"])
app.include_router(sync.router, prefix="/api/v1/sync", tags=["sync"])
app.include_router(dicom.router, prefix="/api/v1/dicom", tags=["dicom"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])

# Health check
@app.get("/health")
async def health_check():
    return {"status": "ok", "service": settings.app_name, "version": settings.app_version}


@app.get("/")
async def root():
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
    }