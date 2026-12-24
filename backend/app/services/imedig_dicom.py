"""
DICOM C-FIND SCU Service for querying IMEDIG PACS.

Allows RadReport to query IMEDIG for studies, patients, and synchronize data.
IMEDIG is another medical imaging server commonly used in Cuban hospitals alongside XAVIA.
"""

import logging
from datetime import datetime, date
from typing import Optional, List, Dict, Any

from pynetdicom import AE
from pynetdicom.sop_class import (
    StudyRootQueryRetrieveInformationModelFind,
    StudyRootQueryRetrieveInformationModelMove,
    PatientRootQueryRetrieveInformationModelFind,
    Verification,
)
from pydicom.dataset import Dataset
from pydicom.uid import ImplicitVRLittleEndian, ExplicitVRLittleEndian

from app.config import get_settings

logger = logging.getLogger(__name__)


class ImedigDICOMClient:
    """DICOM client for querying IMEDIG PACS."""

    def __init__(
        self,
        calling_ae: str = "RADREPORT_SCU",
        called_ae: str = None,
        host: str = None,
        port: int = None,
    ):
        settings = get_settings()
        self.calling_ae = calling_ae
        self.called_ae = called_ae or settings.imedig_ae_title
        self.host = host or settings.imedig_host
        self.port = port or settings.imedig_port
        self.ae = self._create_ae()

    def _create_ae(self) -> AE:
        """Create and configure the Application Entity."""
        ae = AE(ae_title=self.calling_ae.encode())
        ae.maximum_pdu_size = 16384
        ae.network_timeout = 30  # 30 second network timeout
        ae.acse_timeout = 10     # 10 second ACSE timeout
        ae.dimse_timeout = 30    # 30 second DIMSE timeout

        # Add Study Root Q/R Find
        ae.add_requested_context(
            StudyRootQueryRetrieveInformationModelFind,
            transfer_syntax=[ImplicitVRLittleEndian, ExplicitVRLittleEndian],
        )

        # Add Patient Root Q/R Find
        ae.add_requested_context(
            PatientRootQueryRetrieveInformationModelFind,
            transfer_syntax=[ImplicitVRLittleEndian, ExplicitVRLittleEndian],
        )

        # Add Verification
        ae.add_requested_context(
            Verification,
            transfer_syntax=[ImplicitVRLittleEndian, ExplicitVRLittleEndian],
        )

        return ae

    def _associate(self):
        """Create association with IMEDIG."""
        return self.ae.associate(
            self.host, 
            self.port, 
            ae_title=self.called_ae.encode(),
            max_pdu=16384
        )

    def verify(self) -> bool:
        """Verify connectivity with C-ECHO."""
        assoc = self._associate()
        if assoc.is_established:
            status = assoc.send_c_echo()
            assoc.release()
            return status is not None and status.Status == 0x0000
        return False

    def find_studies(
        self,
        patient_name: str = '*',
        patient_id: str = '',
        study_date: str = '',
        study_date_from: str = '',
        study_date_to: str = '',
        modality: str = '',
        study_instance_uid: str = '',
        max_results: int = 500,
    ) -> List[Dict[str, Any]]:
        """
        Query IMEDIG for studies using Study Root C-FIND.

        Returns list of study dictionaries.
        """
        assoc = self._associate()
        if not assoc.is_established:
            logger.error("Failed to associate with IMEDIG")
            return []

        try:
            ds = Dataset()
            ds.QueryRetrieveLevel = 'STUDY'
            ds.PatientName = patient_name
            ds.PatientID = patient_id

            # Handle date range - DICOM StudyDate supports range format: "20240101-20241231"
            if study_date_from and study_date_to:
                ds.StudyDate = f"{study_date_from}-{study_date_to}"
            elif study_date_from:
                ds.StudyDate = study_date_from
            elif study_date:
                ds.StudyDate = study_date
            else:
                ds.StudyDate = ''

            ds.ModalitiesInStudy = modality
            ds.StudyInstanceUID = study_instance_uid

            # Requested return keys (DO NOT overwrite StudyDate - it's the query filter!)
            ds.StudyInstanceUID = ''
            ds.StudyID = ''
            ds.AccessionNumber = ''
            ds.StudyDescription = ''
            ds.ReferringPhysicianName = ''
            # ds.StudyDate = ''  # KEEP THE DATE RANGE FILTER!
            ds.StudyTime = ''
            ds.PatientName = ''
            ds.PatientID = ''
            ds.PatientBirthDate = ''
            ds.PatientSex = ''
            ds.ModalitiesInStudy = ''

            responses = assoc.send_c_find(
                ds,
                StudyRootQueryRetrieveInformationModelFind,
            )

            studies = []
            seen_uids = set()
            for status, identifier in responses:
                if status and status.Status == 0xFF00:  # Pending
                    study_uid = str(identifier.get('StudyInstanceUID', ''))
                    # Deduplicate by StudyInstanceUID (IMEDIG returns one entry per series)
                    if study_uid and study_uid in seen_uids:
                        continue
                    if study_uid:
                        seen_uids.add(study_uid)

                    study_data = {
                        'study_instance_uid': study_uid,
                        'study_id': str(identifier.get('StudyID', '')),
                        'accession_number': str(identifier.get('AccessionNumber', '')),
                        'study_description': str(identifier.get('StudyDescription', '')),
                        'referring_physician': str(identifier.get('ReferringPhysicianName', '')),
                        'study_date': str(identifier.get('StudyDate', '')),
                        'study_time': str(identifier.get('StudyTime', '')),
                        'patient_name': str(identifier.get('PatientName', '')),
                        'patient_id': str(identifier.get('PatientID', '')),
                        'patient_birth_date': str(identifier.get('PatientBirthDate', '')),
                        'patient_sex': str(identifier.get('PatientSex', '')),
                        'modalities_in_study': str(identifier.get('ModalitiesInStudy', '')),
                    }
                    studies.append(study_data)
                    if len(studies) >= max_results:
                        break
                elif status and status.Status == 0x0000:  # Success
                    logger.info(f"C-FIND completed, found {len(studies)} studies in IMEDIG")
                    break
                else:
                    logger.warning(f"C-FIND failed or warning: {status}")

            return studies

        finally:
            assoc.release()

    def find_patients(
        self,
        patient_name: str = '*',
        patient_id: str = '',
        max_results: int = 500,
    ) -> List[Dict[str, Any]]:
        """Query IMEDIG for patients using Patient Root C-FIND."""
        assoc = self._associate()
        if not assoc.is_established:
            logger.error("Failed to associate with IMEDIG")
            return []

        try:
            ds = Dataset()
            ds.QueryRetrieveLevel = 'PATIENT'
            ds.PatientName = patient_name
            ds.PatientID = patient_id

            ds.PatientName = ''
            ds.PatientID = ''
            ds.PatientBirthDate = ''
            ds.PatientSex = ''

            responses = assoc.send_c_find(
                ds,
                PatientRootQueryRetrieveInformationModelFind,
            )

            patients = []
            for status, identifier in responses:
                if status and status.Status == 0xFF00:
                    patient_data = {
                        'patient_name': str(identifier.get('PatientName', '')),
                        'patient_id': str(identifier.get('PatientID', '')),
                        'patient_birth_date': str(identifier.get('PatientBirthDate', '')),
                        'patient_sex': str(identifier.get('PatientSex', '')),
                    }
                    patients.append(patient_data)
                    if len(patients) >= max_results:
                        break
                elif status and status.Status == 0x0000:
                    logger.info(f"Patient C-FIND completed, found {len(patients)} patients in IMEDIG")
                    break

            return patients

        finally:
            assoc.release()

    def find_series(
        self,
        study_instance_uid: str,
        max_results: int = 500,
    ) -> List[Dict[str, Any]]:
        """Query IMEDIG for series within a study."""
        assoc = self._associate()
        if not assoc.is_established:
            logger.error("Failed to associate with IMEDIG")
            return []

        try:
            ds = Dataset()
            ds.QueryRetrieveLevel = 'SERIES'
            ds.StudyInstanceUID = study_instance_uid
            ds.SeriesInstanceUID = ''
            ds.SeriesNumber = ''
            ds.Modality = ''
            ds.SeriesDescription = ''
            ds.NumberOfSeriesRelatedInstances = ''

            responses = assoc.send_c_find(
                ds,
                StudyRootQueryRetrieveInformationModelFind,
            )

            series_list = []
            for status, identifier in responses:
                if status and status.Status == 0xFF00:
                    series_data = {
                        'study_instance_uid': str(identifier.get('StudyInstanceUID', '')),
                        'series_instance_uid': str(identifier.get('SeriesInstanceUID', '')),
                        'series_number': str(identifier.get('SeriesNumber', '')),
                        'modality': str(identifier.get('Modality', '')),
                        'series_description': str(identifier.get('SeriesDescription', '')),
                        'number_of_instances': str(identifier.get('NumberOfSeriesRelatedInstances', '')),
                    }
                    series_list.append(series_data)
                    if len(series_list) >= max_results:
                        break
                elif status and status.Status == 0x0000:
                    break

            return series_list

        finally:
            assoc.release()

    def find_studies_by_date_range(
        self,
        study_date_from: str,
        study_date_to: str,
        modality: str = '',
        max_results: int = 50000,
    ) -> List[Dict[str, Any]]:
        """
        Query IMEDIG for ALL studies within a date range (no patient filter).

        IMEDIG ignores PatientID filter, so we query by date range only
        and get all studies with their correct patient_ids.
        """
        assoc = self._associate()
        if not assoc.is_established:
            logger.error("Failed to associate with IMEDIG")
            return []

        try:
            ds = Dataset()
            ds.QueryRetrieveLevel = 'STUDY'
            ds.PatientName = '*'
            ds.PatientID = ''

            # Date range filter - this IS respected by IMEDIG
            ds.StudyDate = f"{study_date_from}-{study_date_to}"

            ds.ModalitiesInStudy = modality
            ds.StudyInstanceUID = ''

            # Requested return keys (DO NOT overwrite StudyDate!)
            ds.StudyInstanceUID = ''
            ds.StudyID = ''
            ds.AccessionNumber = ''
            ds.StudyDescription = ''
            ds.ReferringPhysicianName = ''
            # ds.StudyDate = ''  # KEEP THE DATE RANGE FILTER!
            ds.StudyTime = ''
            ds.PatientName = ''
            ds.PatientID = ''
            ds.PatientBirthDate = ''
            ds.PatientSex = ''
            ds.ModalitiesInStudy = ''

            responses = assoc.send_c_find(
                ds,
                StudyRootQueryRetrieveInformationModelFind,
            )

            studies = []
            seen_uids = set()
            for status, identifier in responses:
                if status and status.Status == 0xFF00:  # Pending
                    study_uid = str(identifier.get('StudyInstanceUID', ''))
                    # Deduplicate by StudyInstanceUID (IMEDIG returns one entry per series)
                    if study_uid and study_uid in seen_uids:
                        continue
                    if study_uid:
                        seen_uids.add(study_uid)

                    study_data = {
                        'study_instance_uid': study_uid,
                        'study_id': str(identifier.get('StudyID', '')),
                        'accession_number': str(identifier.get('AccessionNumber', '')),
                        'study_description': str(identifier.get('StudyDescription', '')),
                        'referring_physician': str(identifier.get('ReferringPhysicianName', '')),
                        'study_date': str(identifier.get('StudyDate', '')),
                        'study_time': str(identifier.get('StudyTime', '')),
                        'patient_name': str(identifier.get('PatientName', '')),
                        'patient_id': str(identifier.get('PatientID', '')),
                        'patient_birth_date': str(identifier.get('PatientBirthDate', '')),
                        'patient_sex': str(identifier.get('PatientSex', '')),
                        'modalities_in_study': str(identifier.get('ModalitiesInStudy', '')),
                    }
                    studies.append(study_data)
                    if len(studies) >= max_results:
                        break
                elif status and status.Status == 0x0000:  # Success
                    logger.info(f"C-FIND completed, found {len(studies)} studies in date range from IMEDIG")
                    break
                else:
                    logger.warning(f"C-FIND failed or warning: {status}")

            return studies

        finally:
            assoc.release()


# Singleton instance
_imedig_client: Optional[ImedigDICOMClient] = None


def get_imedig_client() -> ImedigDICOMClient:
    """Get or create the IMEDIG DICOM client singleton."""
    global _imedig_client
    if _imedig_client is None:
        _imedig_client = ImedigDICOMClient()
    return _imedig_client