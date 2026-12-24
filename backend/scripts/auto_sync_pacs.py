#!/usr/bin/env python3
"""
Auto-sync script for PACS studies (XAVIA + IMEDIG).
Runs via cron every hour to sync recent studies (last 2 days).
"""
import os
import sys
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, '/media/dany/SALVAS/proyectos/radreport/backend')

from app.services.unified_dicom import get_unified_dicom_service
from app.database import SessionLocal
from app.models import Study, Patient, User, StudyStatus, Modality, UserRole
from app.auth import get_password_hash, get_settings
from sqlalchemy import select
from uuid import uuid4
import re

def infer_modality_from_description(description: str, source_pacs: str) -> str:
    """Infer modality from study description for XAVIA studies."""
    if source_pacs != 'XAVIA' or not description:
        return 'OT'
    
    desc = description.lower()
    # XAVIA study descriptions often contain body part info
    if any(kw in desc for kw in ['cabeza', 'craneo', 'cráneo', 'skull', 'head']):
        return 'CT'  # Head CT is common
    elif any(kw in desc for kw in ['columna', 'cervical', 'dorsal', 'lumbar', 'spine']):
        return 'CR'  # Spine X-ray
    elif any(kw in desc for kw in ['torax', 'tórax', 'chest', 'pulmon', 'pulmón']):
        return 'CR'  # Chest X-ray
    elif any(kw in desc for kw in ['abdomen', 'abdominal', 'abdomen']):
        return 'CR'  # Abdominal X-ray
    elif any(kw in desc for kw in ['mama', 'mamo', 'mamm', 'breast']):
        return 'MG'  # Mammography
    elif any(kw in desc for kw in ['extremidad', 'hombro', 'rodilla', 'codo', 'tobillo', 'muneca', 'muñeca']):
        return 'CR'  # Extremity X-ray
    elif any(kw in desc for kw in ['senos', 'paranasal', 'paranasales', 'seno']):
        return 'CR'  # Sinus X-ray
    return 'OT'

def get_or_create_system_user(db):
    """Get or create the system user for sync operations."""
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
    return system_user

def sync_recent_days(days_back: int = 30, servers: list = None):
    """Sync studies from the last N days from all configured PACS servers."""
    service = get_unified_dicom_service()
    
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y%m%d')
    
    server_names = servers or ["XAVIA", "IMEDIG"]
    print(f"[{datetime.now()}] Auto-sync PACS ({', '.join(server_names)}): {start_date} to {end_date}")
    
    studies = service.find_studies_by_date_range(
        study_date_from=start_date,
        study_date_to=end_date,
        max_results=50000,
        servers=server_names,
    )
    
    if not studies:
        print(f"[{datetime.now()}] No studies found")
        return
    
    # Filter out PhilipsService test entries
    real_studies = [s for s in studies if not s['patient_name'].startswith('PhilipsService')]
    print(f"[{datetime.now()}] Found {len(real_studies)} real studies from {len(studies)} total")
    
    db = SessionLocal()
    try:
        # Get system user
        system_user = get_or_create_system_user(db)
        system_user_id = system_user.id
        
        created = 0
        updated = 0
        errors = 0
        batch_uids = set()
        
        for pacs_study in real_studies:
            try:
                patient_name_dicom = pacs_study.get('patient_name', '')
                if '^' in patient_name_dicom:
                    parts = patient_name_dicom.split('^')
                    last_name = parts[0] if parts[0] else ''
                    first_name = parts[1] if len(parts) > 1 and parts[1] else ''
                else:
                    last_name = patient_name_dicom
                    first_name = ''
                
                patient_id_dicom = pacs_study.get('patient_id', '')
                patient = None
                if patient_id_dicom:
                    patient = db.query(Patient).filter(Patient.mrn == patient_id_dicom).first()
                
                if not patient:
                    patient = Patient(
                        mrn=patient_id_dicom or f'PACS-{uuid4().hex[:8]}',
                        first_name=first_name or 'Desconocido',
                        last_name=last_name or 'Paciente',
                        birth_date=datetime.strptime(pacs_study['patient_birth_date'], '%Y%m%d') if pacs_study.get('patient_birth_date') else None,
                        sex=pacs_study.get('patient_sex', 'O') or 'O',
                    )
                    db.add(patient)
                    db.flush()
                    created += 1
                else:
                    patient.first_name = first_name or patient.first_name
                    patient.last_name = last_name or patient.last_name
                    updated += 1
                
                accession_number = pacs_study.get('accession_number', '')
                study_instance_uid = pacs_study.get('study_instance_uid', '')
                source_pacs = pacs_study.get('source_pacs', 'UNKNOWN')
                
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
                    modality_str = pacs_study.get('modalities_in_study', '') or pacs_study.get('modality', '')
                    source_pacs = pacs_study.get('source_pacs', 'UNKNOWN')
                    if not modality_str and source_pacs == 'XAVIA':
                        modality_str = infer_modality_from_description(
                            pacs_study.get('study_description', ''),
                            source_pacs
                        )
                    if not modality_str:
                        modality_str = 'OT'
                    try:
                        modality_enum = Modality(modality_str)
                    except ValueError:
                        modality_enum = Modality.OT
                    
                    study = Study(
                        accession_number=accession_number or f'PACS-{uuid4().hex[:8]}',
                        patient_id=patient.id,
                        author_id=system_user_id,
                        study_instance_uid=study_instance_uid,
                        modality=modality_enum,
                        study_description=pacs_study.get('study_description', ''),
                        referring_physician=pacs_study.get('referring_physician', ''),
                        study_date=datetime.strptime(pacs_study['study_date'], '%Y%m%d') if pacs_study.get('study_date') else None,
                        study_time=pacs_study.get('study_time', ''),
                        status=StudyStatus.BORRADOR,
                    )
                    db.add(study)
                    created += 1
                    batch_uids.add(study_instance_uid)
                else:
                    study.patient_id = patient.id
                    study.study_description = pacs_study.get('study_description', '') or study.study_description
                    study.referring_physician = pacs_study.get('referring_physician', '') or study.referring_physician
                    study.study_date = datetime.strptime(pacs_study['study_date'], '%Y%m%d') if pacs_study.get('study_date') else study.study_date
                    study.study_time = pacs_study.get('study_time', '') or study.study_time
                    # Update modality if currently OT and we can infer better
                    if study.modality == Modality.OT:
                        source_pacs = pacs_study.get('source_pacs', 'UNKNOWN')
                        inferred = infer_modality_from_description(
                            pacs_study.get('study_description', ''),
                            source_pacs
                        )
                        if inferred != 'OT':
                            try:
                                study.modality = Modality(inferred)
                            except ValueError:
                                pass
                    updated += 1
                    
            except Exception as e:
                print(f"[{datetime.now()}] Error processing study from {pacs_study.get('source_pacs', 'UNKNOWN')}: {e}")
                db.rollback()
                errors += 1
        
        db.commit()
        print(f"[{datetime.now()}] Auto-sync done: +{created} new, ~{updated} updated, {errors} errors")
        
    except Exception as e:
        print(f"[{datetime.now()}] Auto-sync failed: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == '__main__':
    # Can pass server names as arguments: python auto_sync_pacs.py XAVIA IMEDIG
    servers = sys.argv[1:] if len(sys.argv) > 1 else None
    sync_recent_days(30, servers)