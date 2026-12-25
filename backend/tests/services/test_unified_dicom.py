"""Tests for Unified DICOM service."""
import pytest
from unittest.mock import Mock, MagicMock, patch, PropertyMock
from datetime import date


class TestUnifiedDICOMService:
    """Test UnifiedDICOMService class."""

    @pytest.fixture
    def mock_xavia_client(self):
        """Mock XAVIA client."""
        with patch('app.services.unified_dicom.get_xavia_client') as mock:
            client = MagicMock()
            mock.return_value = client
            yield client

    @pytest.fixture
    def mock_imedig_client(self):
        """Mock IMEDIG client."""
        with patch('app.services.unified_dicom.get_imedig_client') as mock:
            client = MagicMock()
            mock.return_value = client
            yield client

    @pytest.fixture
    def service(self, mock_xavia_client, mock_imedig_client):
        """Create service with mocked clients."""
        from app.services.unified_dicom import UnifiedDICOMService
        service = UnifiedDICOMService()
        return service

    def test_init_initializes_servers(self, mock_xavia_client, mock_imedig_client):
        """Test initialization creates both server configs."""
        from app.services.unified_dicom import UnifiedDICOMService
        service = UnifiedDICOMService()
        
        assert len(service.servers) == 2
        assert service.servers[0].name == "XAVIA"
        assert service.servers[1].name == "IMEDIG"
        assert service.servers[0].priority == 0
        assert service.servers[1].priority == 1

    def test_get_enabled_servers_returns_enabled(self, service):
        """Test get_enabled_servers returns only enabled servers."""
        enabled = service.get_enabled_servers()
        
        assert len(enabled) == 2
        assert all(s.enabled for s in enabled)

    def test_get_enabled_servers_excludes_disabled(self, service):
        """Test get_enabled_servers excludes disabled servers."""
        service.servers[1].enabled = False
        enabled = service.get_enabled_servers()
        
        assert len(enabled) == 1
        assert enabled[0].name == "XAVIA"

    def test_verify_all_returns_results(self, service, mock_xavia_client, mock_imedig_client):
        """Test verify_all returns dict of results."""
        mock_xavia_client.verify.return_value = True
        mock_imedig_client.verify.return_value = False
        
        results = service.verify_all()
        
        assert results["XAVIA"] is True
        assert results["IMEDIG"] is False
        mock_xavia_client.verify.assert_called_once()
        mock_imedig_client.verify.assert_called_once()

    def test_verify_all_handles_exceptions(self, service, mock_xavia_client, mock_imedig_client):
        """Test verify_all handles exceptions gracefully."""
        mock_xavia_client.verify.side_effect = Exception("Connection failed")
        mock_imedig_client.verify.return_value = True
        
        results = service.verify_all()
        
        assert results["XAVIA"] is False
        assert results["IMEDIG"] is True

    def test_find_studies_queries_all_servers(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_studies queries all enabled servers."""
        mock_xavia_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.5", "study_id": "S1", "study_date": "20240115"}
        ]
        mock_imedig_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.6", "study_id": "S2", "study_date": "20240116"}
        ]
        
        results = service.find_studies()
        
        assert len(results) == 2
        mock_xavia_client.find_studies.assert_called_once()
        mock_imedig_client.find_studies.assert_called_once()

    def test_find_studies_deduplicates_by_uid(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_studies deduplicates by StudyInstanceUID."""
        # Both servers return same study
        mock_xavia_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.5", "study_id": "S1", "study_date": "20240115"}
        ]
        mock_imedig_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.5", "study_id": "S1", "study_date": "20240115"}
        ]
        
        results = service.find_studies()
        
        assert len(results) == 1
        assert results[0]["source_pacs"] == "XAVIA"  # First server wins

    def test_find_studies_adds_source_pacs(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_studies adds source_pacs field."""
        mock_xavia_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.5", "study_date": "20240115"}
        ]
        
        results = service.find_studies()
        
        assert results[0]["source_pacs"] == "XAVIA"

    def test_find_studies_sorts_by_date_desc(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_studies sorts by study date descending."""
        mock_xavia_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.5", "study_date": "20240115"}
        ]
        mock_imedig_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.6", "study_date": "20240120"}
        ]
        
        results = service.find_studies()
        
        assert results[0]["study_date"] == "20240120"  # Newer first
        assert results[1]["study_date"] == "20240115"

    def test_find_studies_respects_max_results(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_studies respects max_results limit."""
        mock_xavia_client.find_studies.return_value = [
            {"study_instance_uid": f"1.2.3.4.{i}", "study_date": "20240115"} for i in range(5)
        ]
        mock_imedig_client.find_studies.return_value = [
            {"study_instance_uid": f"1.2.3.5.{i}", "study_date": "20240116"} for i in range(5)
        ]
        
        results = service.find_studies(max_results=3)
        
        assert len(results) == 3

    def test_find_studies_filters_by_server_list(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_studies filters by server list."""
        mock_xavia_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.5", "study_date": "20240115"}
        ]
        mock_imedig_client.find_studies.return_value = [
            {"study_instance_uid": "1.2.3.4.6", "study_date": "20240116"}
        ]
        
        results = service.find_studies(servers=["XAVIA"])
        
        assert len(results) == 1
        assert results[0]["source_pacs"] == "XAVIA"
        mock_imedig_client.find_studies.assert_not_called()

    def test_find_studies_by_date_range(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_studies_by_date_range."""
        mock_xavia_client.find_studies_by_date_range.return_value = [
            {"study_instance_uid": "1.2.3.4.5", "study_date": "20240115"}
        ]
        mock_imedig_client.find_studies_by_date_range.return_value = [
            {"study_instance_uid": "1.2.3.4.6", "study_date": "20240120"}
        ]
        
        results = service.find_studies_by_date_range("20240101", "20240131")
        
        assert len(results) == 2
        mock_xavia_client.find_studies_by_date_range.assert_called_once_with(
            study_date_from="20240101",
            study_date_to="20240131",
            modality="",
            max_results=50000,
        )

    def test_find_patients_deduplicates(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_patients deduplicates by patient_id."""
        mock_xavia_client.find_patients.return_value = [
            {"patient_id": "MRN123", "patient_name": "DOE^JOHN"}
        ]
        mock_imedig_client.find_patients.return_value = [
            {"patient_id": "MRN123", "patient_name": "DOE^JOHN"}
        ]
        
        results = service.find_patients()
        
        assert len(results) == 1
        assert results[0]["source_pacs"] == "XAVIA"

    def test_find_patients_adds_source(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_patients adds source_pacs."""
        mock_xavia_client.find_patients.return_value = [
            {"patient_id": "MRN123", "patient_name": "DOE^JOHN"}
        ]
        
        results = service.find_patients()
        
        assert results[0]["source_pacs"] == "XAVIA"

    def test_find_series_deduplicates(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_series deduplicates by series_instance_uid."""
        mock_xavia_client.find_series.return_value = [
            {"series_instance_uid": "1.2.3.4.5.1", "modality": "CT"}
        ]
        mock_imedig_client.find_series.return_value = [
            {"series_instance_uid": "1.2.3.4.5.1", "modality": "CT"}
        ]
        
        results = service.find_series("1.2.3.4.5")
        
        assert len(results) == 1

    def test_find_series_adds_source(self, service, mock_xavia_client, mock_imedig_client):
        """Test find_series adds source_pacs."""
        mock_xavia_client.find_series.return_value = [
            {"series_instance_uid": "1.2.3.4.5.1", "modality": "CT"}
        ]
        
        results = service.find_series("1.2.3.4.5")
        
        assert results[0]["source_pacs"] == "XAVIA"


class TestUnifiedServiceSingleton:
    """Test unified service singleton."""

    def test_get_unified_dicom_service(self):
        """Test get_unified_dicom_service returns singleton."""
        from app.services.unified_dicom import get_unified_dicom_service
        import app.services.unified_dicom as unified_module
        
        unified_module._unified_dicom_service = None
        
        service1 = get_unified_dicom_service()
        service2 = get_unified_dicom_service()
        
        assert service1 is service2
        assert service1 is not None