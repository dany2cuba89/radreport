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
from app.models import Study, Patient, StudyStatus, Modality
from uuid import uuid4

def sync_recent_days(days_back: int = 2, servers: list = None):
    """Sync studies from the last N days from all configured PACS servers."""
    service = get_unified_dicom_service()
    
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y%m%d')
    
    server_names = servers or ["XAVIA", "IMEDIG"]
    print(f"[{datetime.now()}] Auto-sync PACS ({', '.join(server_names)}): {start_date} to {end_date}")
    
    studies = service.find_studies_by_date_range(
        study_date_from=start_date,
        study_date_to=end_date,
        max_results=5000,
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
                    modality_str = pacs_study.get('modalities_in_study', '') or pacs_study.get('modality', '') or 'OT'
                    try:
                        modality_enum = Modality(modality_str)
                    except ValueError:
                        modality_enum = Modality.OT
                    
                    study = Study(
                        accession_number=accession_number or f'PACS-{uuid4().hex[:8]}',
                        patient_id=patient.id,
                        author_id='3bbaaf73-d0d7-4be6-ad8e-7bf9fdf70cf5',  # Default admin user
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
    sync_recent_days(2, servers)