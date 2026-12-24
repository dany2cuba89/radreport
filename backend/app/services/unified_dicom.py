"""
Unified DICOM Service for querying multiple PACS servers (XAVIA, IMEDIG).

Provides a single interface to query both XAVIA and IMEDIG servers,
merging results and deduplicating by StudyInstanceUID.
"""

import logging
from datetime import date, datetime
from typing import Optional, List, Dict, Any, Set
from dataclasses import dataclass

from app.services.xavia_dicom import XaviaDICOMClient, get_xavia_client
from app.services.imedig_dicom import ImedigDICOMClient, get_imedig_client

logger = logging.getLogger(__name__)


@dataclass
class PacsServerConfig:
    """Configuration for a PACS server."""
    name: str
    client: object  # XaviaDICOMClient or ImedigDICOMClient
    enabled: bool = True
    priority: int = 0  # Lower = higher priority


class UnifiedDICOMService:
    """Unified service for querying multiple PACS servers."""

    def __init__(self):
        self.servers: List[PacsServerConfig] = []
        self._initialize_servers()

    def _initialize_servers(self):
        """Initialize PACS servers from configuration."""
        # XAVIA (default: 172.16.1.9:104)
        self.servers.append(PacsServerConfig(
            name="XAVIA",
            client=get_xavia_client(),
            enabled=True,
            priority=0,
        ))

        # IMEDIG (default: 172.16.1.8:104)
        self.servers.append(PacsServerConfig(
            name="IMEDIG",
            client=get_imedig_client(),
            enabled=True,
            priority=1,
        ))

        # Sort by priority
        self.servers.sort(key=lambda s: s.priority)

    def get_enabled_servers(self) -> List[PacsServerConfig]:
        """Get list of enabled servers sorted by priority."""
        return [s for s in self.servers if s.enabled]

    def verify_all(self) -> Dict[str, bool]:
        """Verify connectivity to all enabled servers."""
        results = {}
        for server in self.get_enabled_servers():
            try:
                results[server.name] = server.client.verify()
            except Exception as e:
                logger.error(f"Verification failed for {server.name}: {e}")
                results[server.name] = False
        return results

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
        servers: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query all enabled servers for studies, merge and deduplicate results.

        Args:
            servers: Optional list of server names to query (e.g., ["XAVIA", "IMEDIG"])
                    If None, queries all enabled servers.
        """
        all_studies = []
        seen_uids: Set[str] = set()

        target_servers = self.get_enabled_servers()
        if servers:
            target_servers = [s for s in target_servers if s.name in servers]

        for server in target_servers:
            try:
                logger.info(f"Querying {server.name} for studies...")
                studies = server.client.find_studies(
                    patient_name=patient_name,
                    patient_id=patient_id,
                    study_date=study_date,
                    study_date_from=study_date_from,
                    study_date_to=study_date_to,
                    modality=modality,
                    study_instance_uid=study_instance_uid,
                    max_results=max_results,
                )

                # Deduplicate by StudyInstanceUID across all servers
                for study in studies:
                    uid = study.get('study_instance_uid', '')
                    if uid and uid not in seen_uids:
                        seen_uids.add(uid)
                        study['source_pacs'] = server.name
                        all_studies.append(study)

            except Exception as e:
                logger.error(f"Error querying {server.name}: {e}")

        # Sort by study date descending (newest first)
        all_studies.sort(key=lambda s: s.get('study_date', ''), reverse=True)
        return all_studies[:max_results]

    def find_studies_by_date_range(
        self,
        study_date_from: str,
        study_date_to: str,
        modality: str = '',
        max_results: int = 50000,
        servers: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query all enabled servers for ALL studies within a date range.

        This is the main method for bulk synchronization.
        """
        all_studies = []
        seen_uids: Set[str] = set()

        target_servers = self.get_enabled_servers()
        if servers:
            target_servers = [s for s in target_servers if s.name in servers]

        for server in target_servers:
            try:
                logger.info(f"Querying {server.name} for studies in date range {study_date_from}-{study_date_to}...")
                studies = server.client.find_studies_by_date_range(
                    study_date_from=study_date_from,
                    study_date_to=study_date_to,
                    modality=modality,
                    max_results=max_results,
                )

                # Deduplicate by StudyInstanceUID across all servers
                for study in studies:
                    uid = study.get('study_instance_uid', '')
                    if uid and uid not in seen_uids:
                        seen_uids.add(uid)
                        study['source_pacs'] = server.name
                        all_studies.append(study)

            except Exception as e:
                logger.error(f"Error querying {server.name}: {e}")

        # Sort by study date descending
        all_studies.sort(key=lambda s: s.get('study_date', ''), reverse=True)
        return all_studies[:max_results]

    def find_patients(
        self,
        patient_name: str = '*',
        patient_id: str = '',
        max_results: int = 500,
        servers: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query all enabled servers for patients, merge and deduplicate results.
        """
        all_patients = []
        seen_ids: Set[str] = set()

        target_servers = self.get_enabled_servers()
        if servers:
            target_servers = [s for s in target_servers if s.name in servers]

        for server in target_servers:
            try:
                patients = server.client.find_patients(
                    patient_name=patient_name,
                    patient_id=patient_id,
                    max_results=max_results,
                )

                for patient in patients:
                    pid = patient.get('patient_id', '')
                    if pid and pid not in seen_ids:
                        seen_ids.add(pid)
                        patient['source_pacs'] = server.name
                        all_patients.append(patient)

            except Exception as e:
                logger.error(f"Error querying patients from {server.name}: {e}")

        return all_patients[:max_results]

    def find_series(
        self,
        study_instance_uid: str,
        max_results: int = 500,
        servers: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query all enabled servers for series within a study.
        """
        all_series = []
        seen_uids: Set[str] = set()

        target_servers = self.get_enabled_servers()
        if servers:
            target_servers = [s for s in target_servers if s.name in servers]

        for server in target_servers:
            try:
                series = server.client.find_series(
                    study_instance_uid=study_instance_uid,
                    max_results=max_results,
                )

                for s in series:
                    uid = s.get('series_instance_uid', '')
                    if uid and uid not in seen_uids:
                        seen_uids.add(uid)
                        s['source_pacs'] = server.name
                        all_series.append(s)

            except Exception as e:
                logger.error(f"Error querying series from {server.name}: {e}")

        return all_series[:max_results]


# Singleton instance
_unified_dicom_service: Optional[UnifiedDICOMService] = None


def get_unified_dicom_service() -> UnifiedDICOMService:
    """Get or create the unified DICOM service singleton."""
    global _unified_dicom_service
    if _unified_dicom_service is None:
        _unified_dicom_service = UnifiedDICOMService()
    return _unified_dicom_service