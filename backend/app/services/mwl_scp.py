"""
DICOM Modality Worklist (MWL) SCP Service for RadReport.

Listens on port 104 (configurable) with AE Title RADREPORT_MWL.
Serves worklist items from RadReport database (studies with status 'recibido' or 'revisado').

DICOM Standard: PS3.4 - Modality Worklist Information Model - FIND (1.2.840.10008.5.1.4.31)
"""

import logging
import threading
from datetime import datetime, date, time
from typing import Optional, List, Generator
from contextlib import contextmanager

from pynetdicom import AE, evt, AllStoragePresentationContexts
from pynetdicom.sop_class import (
    ModalityWorklistInformationFind,
    Verification,
)
from pydicom.dataset import Dataset
from pydicom.uid import ImplicitVRLittleEndian, ExplicitVRLittleEndian

from app.database import get_sync_db
from app.models import Study, Patient, User, StudyStatus, Modality

logger = logging.getLogger(__name__)


class MWLSCPService:
    """DICOM Modality Worklist SCP Service."""

    def __init__(
        self,
        ae_title: str = "RADREPORT_MWL",
        port: int = 104,
        bind_address: str = "127.0.0.1",  # Default to localhost for security
        max_pdu_size: int = 16384,
        allowed_ae_titles: Optional[List[str]] = None,
    ):
        self.ae_title = ae_title
        self.port = port
        self.bind_address = bind_address
        self.max_pdu_size = max_pdu_size
        self.allowed_ae_titles = allowed_ae_titles or []
        self.ae = None
        self.server_thread: Optional[threading.Thread] = None
        self.running = False

    def _create_ae(self) -> AE:
        """Create and configure the Application Entity."""
        ae = AE(ae_title=self.ae_title.encode())
        ae.maximum_pdu_size = self.max_pdu_size

        # Add MWL SCP presentation context
        ae.add_supported_context(
            ModalityWorklistInformationFind,
            transfer_syntax=[ImplicitVRLittleEndian, ExplicitVRLittleEndian],
        )

        # Add Verification (C-ECHO) SCP
        ae.add_supported_context(
            Verification,
            transfer_syntax=[ImplicitVRLittleEndian, ExplicitVRLittleEndian],
        )

        return ae

    @contextmanager
    def _get_db(self):
        """Get database session."""
        db = next(get_sync_db())
        try:
            yield db
        finally:
            db.close()

    def _handle_c_echo(self, event):
        """Handle C-ECHO (Verification) request."""
        logger.info(f"C-ECHO received from {event.assoc.requestor.ae_title}")
        return 0x0000  # Success

    def _handle_c_find(self, event):
        """Handle C-FIND request for Modality Worklist."""
        # Validate requesting AE title against allowlist
        if self.allowed_ae_titles:
            requestor_ae = event.assoc.requestor.ae_title.decode() if isinstance(event.assoc.requestor.ae_title, bytes) else event.assoc.requestor.ae_title
            if requestor_ae not in self.allowed_ae_titles:
                logger.warning(f"C-FIND MWL rejected: AE title '{requestor_ae}' not in allowlist")
                yield (0xC000, Dataset())  # Unable to process
                return
        
        logger.info(f"C-FIND MWL received from {event.assoc.requestor.ae_title}")

        # Parse the query dataset
        query_ds = event.identifier
        logger.debug(f"Query dataset: {query_ds}")

        # Yield matching worklist items
        try:
            for status, identifier in self._query_worklist(query_ds):
                yield (status, identifier)
        except Exception as e:
            logger.exception(f"Error in MWL C-FIND handler: {e}")
            # Yield error status
            yield (0xC000, Dataset())  # Unable to process

    def _query_worklist(self, query_ds: Dataset) -> Generator[tuple, None, None]:
        """
        Query the database for matching worklist items.

        Returns generator of (status, identifier) tuples.
        Status 0xFF00 = Pending (more results)
        Status 0x0000 = Success (last result)
        """
        with self._get_db() as db:
            # Build query for studies that need to be performed
            # Status: recibido (pending review) or revisado (awaiting specialist approval)
            query = db.query(Study).join(Patient).join(User, Study.author_id == User.id).filter(
                Study.status.in_([StudyStatus.RECIBIDO, StudyStatus.REVISADO])
            )

            # Apply filters from query dataset
            patient_name_filter = None
            if hasattr(query_ds, 'PatientName') and query_ds.PatientName:
                patient_name = str(query_ds.PatientName)
                # Validate PatientName to prevent wildcard DoS
                if len(patient_name) > 128:
                    logger.warning(f"MWL C-FIND rejected: PatientName too long ({len(patient_name)} chars)")
                    yield (0xC000, Dataset())
                    return
                # Limit wildcards to prevent full table scan
                if patient_name.count('*') + patient_name.count('?') > 2:
                    logger.warning(f"MWL C-FIND rejected: Too many wildcards in PatientName")
                    yield (0xC000, Dataset())
                    return
                patient_name = patient_name.replace('*', '%').replace('?', '_')
                patient_name_filter = (Patient.first_name + ' ' + Patient.last_name).ilike(patient_name)

            if hasattr(query_ds, 'PatientID') and query_ds.PatientID:
                query = query.filter(Patient.mrn == query_ds.PatientID)

            if hasattr(query_ds, 'AccessionNumber') and query_ds.AccessionNumber:
                query = query.filter(Study.accession_number == query_ds.AccessionNumber)

            if hasattr(query_ds, 'StudyInstanceUID') and query_ds.StudyInstanceUID:
                query = query.filter(Study.study_instance_uid == query_ds.StudyInstanceUID)

            if hasattr(query_ds, 'Modality') and query_ds.Modality:
                query = query.filter(Study.modality == query_ds.Modality)

            if hasattr(query_ds, 'ScheduledProcedureStepSequence') and query_ds.ScheduledProcedureStepSequence:
                sps = query_ds.ScheduledProcedureStepSequence[0]
                if hasattr(sps, 'ScheduledStationAETitle') and sps.ScheduledStationAETitle:
                    # Filter by modality AE title if needed
                    pass
                if hasattr(sps, 'ScheduledProcedureStepStartDate') and sps.ScheduledProcedureStepStartDate:
                    try:
                        start_date = datetime.strptime(str(sps.ScheduledProcedureStepStartDate), '%Y%m%d').date()
                        query = query.filter(Study.study_date >= start_date)
                    except ValueError:
                        pass
                if hasattr(sps, 'Modality') and sps.Modality:
                    query = query.filter(Study.modality == sps.Modality)

            # Apply patient name filter if present (after all joins to avoid duplicate joins)
            if patient_name_filter is not None:
                query = query.filter(patient_name_filter)

            # Limit results
            studies = query.order_by(Study.study_date, Study.study_time).limit(200).all()

            logger.info(f"MWL query returned {len(studies)} studies")

            for i, study in enumerate(studies):
                is_last = (i == len(studies) - 1)
                status = 0x0000 if is_last else 0xFF00
                identifier = self._build_mwl_item(study, query_ds)
                yield (status, identifier)

            # If no results, yield success with empty dataset
            if not studies:
                yield (0x0000, Dataset())

    def _build_mwl_item(self, study: Study, query_ds: Dataset) -> Dataset:
        """Build a Modality Worklist item from a Study."""
        patient = study.patient
        author = study.author

        ds = Dataset()

        # Patient Identification
        ds.PatientName = f"{patient.last_name}^{patient.first_name}"
        ds.PatientID = patient.mrn
        # CI (Cuban national ID) removed from MWL response - not required for imaging procedure
        # if patient.ci:
        #     ds.OtherPatientIDs = patient.ci  # Cuban CI - REMOVED for privacy
        if patient.birth_date:
            ds.PatientBirthDate = patient.birth_date.strftime('%Y%m%d')
        ds.PatientSex = patient.sex or 'O'

        # Patient Demographic (optional)
        if patient.address:
            ds.PatientAddress = patient.address
        if patient.phone:
            ds.PatientTelephoneNumbers = patient.phone

        # Scheduled Procedure Step Sequence (required)
        sps = Dataset()
        sps.ScheduledProcedureStepSequence = [Dataset()]
        sps_item = sps.ScheduledProcedureStepSequence[0]

        # Scheduled Procedure Step ID - use accession number
        sps_item.ScheduledProcedureStepID = study.accession_number

        # Scheduled Station AE Title - the modality that should perform this
        # In a real setup, this would match the requesting modality's AE Title
        sps_item.ScheduledStationAETitle = getattr(query_ds, 'ScheduledStationAETitle', '') or ''

        # Scheduled Procedure Step Start Date/Time
        if study.study_date:
            sps_item.ScheduledProcedureStepStartDate = study.study_date.strftime('%Y%m%d')
        else:
            sps_item.ScheduledProcedureStepStartDate = date.today().strftime('%Y%m%d')

        if study.study_time:
            sps_item.ScheduledProcedureStepStartTime = study.study_time
        else:
            sps_item.ScheduledProcedureStepStartTime = datetime.now().strftime('%H%M%S')

        # Modality
        sps_item.Modality = study.modality.value if isinstance(study.modality, Modality) else study.modality

        # Scheduled Performing Physician's Name
        if author and author.full_name:
            sps_item.ScheduledPerformingPhysicianName = author.full_name.replace(' ', '^')

        # Scheduled Procedure Step Description
        sps_item.ScheduledProcedureStepDescription = study.study_description or ''

        # Scheduled Protocol Code Sequence (optional)
        if study.body_part:
            sps_item.ScheduledProtocolCodeSequence = [Dataset()]
            sps_item.ScheduledProtocolCodeSequence[0].CodeValue = study.body_part
            sps_item.ScheduledProtocolCodeSequence[0].CodingSchemeDesignator = 'SRT'
            sps_item.ScheduledProtocolCodeSequence[0].CodeMeaning = study.body_part

        ds.ScheduledProcedureStepSequence = sps.ScheduledProcedureStepSequence

        # Requested Procedure
        ds.RequestedProcedureID = study.accession_number
        ds.RequestedProcedureDescription = study.study_description or ''
        ds.RequestedProcedureCodeSequence = [Dataset()]
        ds.RequestedProcedureCodeSequence[0].CodeValue = study.body_part or ''
        ds.RequestedProcedureCodeSequence[0].CodingSchemeDesignator = 'SRT'
        ds.RequestedProcedureCodeSequence[0].CodeMeaning = study.study_description or ''

        # Study Instance UID - critical for linking acquisition to study
        if study.study_instance_uid:
            ds.StudyInstanceUID = study.study_instance_uid
        else:
            # Generate one if not set (should be set when study is created)
            import uuid
            ds.StudyInstanceUID = f"1.2.840.113619.2.55.3.{uuid.uuid4().int}"

        # Referenced Study Sequence (optional)
        ds.ReferencedStudySequence = [Dataset()]
        ds.ReferencedStudySequence[0].ReferencedSOPClassUID = '1.2.840.10008.3.1.2.3.1'  # Detached Study Management
        ds.ReferencedStudySequence[0].ReferencedSOPInstanceUID = ds.StudyInstanceUID

        # Referring Physician
        if study.referring_physician:
            ds.ReferringPhysicianName = study.referring_physician.replace(' ', '^')

        # Admission ID (optional)
        ds.AdmissionID = patient.mrn

        # Additional MWL fields that modalities may expect
        ds.RequestingPhysician = ds.ReferringPhysicianName if hasattr(ds, 'ReferringPhysicianName') else ''
        ds.RequestingService = 'RADIOLOGIA'

        return ds

    def start(self, background: bool = True):
        """Start the MWL SCP server."""
        if self.running:
            logger.warning("MWL SCP already running")
            return

        self.ae = self._create_ae()
        self.running = True

        def run_server():
            logger.info(f"Starting MWL SCP on {self.bind_address}:{self.port} (AE: {self.ae_title})")
            try:
                self.ae.start_server(
                    (self.bind_address, self.port),
                    block=True,
                    evt_handlers=[
                        (evt.EVT_C_FIND, self._handle_c_find),
                        (evt.EVT_C_ECHO, self._handle_c_echo),
                    ],
                )
            except Exception as e:
                logger.error(f"MWL SCP server error: {e}")
            finally:
                self.running = False

        if background:
            self.server_thread = threading.Thread(target=run_server, daemon=True)
            self.server_thread.start()
            logger.info("MWL SCP started in background thread")
        else:
            run_server()

    def stop(self):
        """Stop the MWL SCP server."""
        if self.ae and self.running:
            logger.info("Stopping MWL SCP...")
            self.ae.shutdown()
            self.running = False
            if self.server_thread:
                self.server_thread.join(timeout=5)
            logger.info("MWL SCP stopped")


# Singleton instance
_mwl_scp_instance: Optional[MWLSCPService] = None


def get_mwl_scp() -> MWLSCPService:
    """Get or create the MWL SCP singleton."""
    global _mwl_scp_instance
    if _mwl_scp_instance is None:
        _mwl_scp_instance = MWLSCPService()
    return _mwl_scp_instance


def start_mwl_scp(ae_title: str = "RADREPORT_MWL", port: int = 104, bind_address: str = "127.0.0.1", allowed_ae_titles: Optional[List[str]] = None):
    """Start the MWL SCP service."""
    global _mwl_scp_instance
    if _mwl_scp_instance is not None:
        _mwl_scp_instance.stop()
    _mwl_scp_instance = MWLSCPService(ae_title=ae_title, port=port, bind_address=bind_address, allowed_ae_titles=allowed_ae_titles)
    _mwl_scp_instance.start(background=True)
    return _mwl_scp_instance


def stop_mwl_scp():
    """Stop the MWL SCP service."""
    global _mwl_scp_instance
    if _mwl_scp_instance:
        _mwl_scp_instance.stop()
        _mwl_scp_instance = None