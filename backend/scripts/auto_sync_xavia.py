#!/usr/bin/env python3
"""
Auto-sync script for XAVIA studies.
Runs via cron every hour to sync recent studies (last 2 days).
"""
import os
import sys
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, '/media/dany/SALVAS/proyectos/radreport/backend')

from app.services.xavia_dicom import get_xavia_client
from app.database import SessionLocal
from app.models import Study, Patient, User, StudyStatus, Modality, UserRole
from app.auth import get_password_hash, get_settings
from uuid import uuid4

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

def sync_recent_days(days_back: int = 2):
    """Sync studies from the last N days."""
    client = get_xavia_client()
    
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y%m%d')
    
    print(f"[{datetime.now()}] Auto-sync XAVIA: {start_date} to {end_date}")
    
    studies = client.find_studies_by_date_range(
        study_date_from=start_date,
        study_date_to=end_date,
        max_results=5000,
    )
    
    if not studies:
        print(f"[{datetime.now()}] No studies found")
        return
    
    real_studies = [s for s in studies if not s['patient_name'].startswith('PhilipsService')]
    print(f"[{datetime.now()}] Found {len(real_studies)} real studies")
    
    db = SessionLocal()
    try:
        # Get system user
        system_user = get_or_create_system_user(db)
        system_user_id = system_user.id
        
        created = 0
        updated = 0
        errors = 0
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
                print(f"[{datetime.now()}] Error processing study: {e}")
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
    sync_recent_days(2)