"""Tests for XAVIA DICOM service."""
import pytest
from unittest.mock import Mock, MagicMock, patch, PropertyMock
from pydicom.dataset import Dataset
from pydicom.uid import ImplicitVRLittleEndian


class TestXaviaDICOMClient:
    """Test XaviaDICOMClient class."""

    @pytest.fixture
    def mock_ae(self):
        """Mock pynetdicom AE."""
        with patch('app.services.xavia_dicom.AE') as mock_ae_class:
            mock_ae = MagicMock()
            mock_ae_class.return_value = mock_ae
            yield mock_ae

    @pytest.fixture
    def client(self, mock_ae):
        """Create client with mocked AE."""
        from app.services.xavia_dicom import XaviaDICOMClient
        client = XaviaDICOMClient(
            calling_ae="TEST_SCU",
            called_ae="TEST_PACS",
            host="127.0.0.1",
            port=104,
        )
        return client

    def test_init_sets_attributes(self, mock_ae):
        """Test initialization sets correct attributes."""
        from app.services.xavia_dicom import XaviaDICOMClient
        client = XaviaDICOMClient(
            calling_ae="RADREPORT_SCU",
            called_ae="XaviaServer",
            host="172.16.1.9",
            port=104,
        )
        assert client.calling_ae == "RADREPORT_SCU"
        assert client.called_ae == "XaviaServer"
        assert client.host == "172.16.1.9"
        assert client.port == 104

    def test_create_ae_adds_contexts(self, mock_ae):
        """Test _create_ae adds required presentation contexts."""
        from app.services.xavia_dicom import XaviaDICOMClient
        client = XaviaDICOMClient()
        
        # Verify AE was created
        mock_ae.add_requested_context.assert_called()
        
        # Check contexts added (Study Root, Patient Root, Verification)
        calls = mock_ae.add_requested_context.call_args_list
        assert len(calls) >= 3

    def test_verify_returns_true_on_success(self, client, mock_ae):
        """Test verify returns True on successful C-ECHO."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        mock_assoc.send_c_echo.return_value = MagicMock(Status=0x0000)
        mock_ae.associate.return_value = mock_assoc
        
        result = client.verify()
        
        assert result is True
        mock_ae.associate.assert_called_once()
        mock_assoc.send_c_echo.assert_called_once()
        mock_assoc.release.assert_called_once()

    def test_verify_returns_false_on_assoc_failure(self, client, mock_ae):
        """Test verify returns False when association fails."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = False
        mock_ae.associate.return_value = mock_assoc
        
        result = client.verify()
        
        assert result is False

    def test_verify_returns_false_on_echo_failure(self, client, mock_ae):
        """Test verify returns False when C-ECHO fails."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        mock_assoc.send_c_echo.return_value = MagicMock(Status=0xC000)
        mock_ae.associate.return_value = mock_assoc
        
        result = client.verify()
        
        assert result is False

    def test_find_studies_returns_empty_on_assoc_failure(self, client, mock_ae):
        """Test find_studies returns empty list when association fails."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = False
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.xavia_dicom import XaviaDICOMClient
        client2 = XaviaDICOMClient()
        result = client2.find_studies()
        
        assert result == []

    def test_find_studies_processes_responses(self, client, mock_ae):
        """Test find_studies processes C-FIND responses correctly."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        # Create mock responses
        ds1 = Dataset()
        ds1.StudyInstanceUID = "1.2.3.4.5"
        ds1.StudyID = "STUDY001"
        ds1.AccessionNumber = "ACC001"
        ds1.StudyDescription = "CT HEAD"
        ds1.ReferringPhysicianName = "DR SMITH"
        ds1.StudyDate = "20240115"
        ds1.StudyTime = "103000"
        ds1.PatientName = "DOE^JOHN"
        ds1.PatientID = "MRN123"
        ds1.PatientBirthDate = "19800101"
        ds1.PatientSex = "M"
        ds1.ModalitiesInStudy = "CT"
        
        ds2 = Dataset()
        ds2.StudyInstanceUID = "1.2.3.4.5"  # Duplicate UID
        ds2.StudyID = "STUDY002"
        
        ds3 = Dataset()
        ds3.StudyInstanceUID = "1.2.3.4.6"
        ds3.StudyID = "STUDY003"
        ds3.AccessionNumber = "ACC002"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds1),
            (MagicMock(Status=0xFF00), ds2),
            (MagicMock(Status=0xFF00), ds3),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.xavia_dicom import XaviaDICOMClient
        client2 = XaviaDICOMClient()
        result = client2.find_studies()
        
        # Should deduplicate by StudyInstanceUID
        assert len(result) == 2
        assert result[0]['study_instance_uid'] == "1.2.3.4.5"
        assert result[1]['study_instance_uid'] == "1.2.3.4.6"

    def test_find_patients_returns_list(self, client, mock_ae):
        """Test find_patients returns patient list."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        ds = Dataset()
        ds.PatientName = "DOE^JANE"
        ds.PatientID = "MRN456"
        ds.PatientBirthDate = "19900101"
        ds.PatientSex = "F"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.xavia_dicom import XaviaDICOMClient
        client2 = XaviaDICOMClient()
        result = client2.find_patients(patient_id="MRN456")
        
        assert len(result) == 1
        assert result[0]['patient_id'] == "MRN456"
        assert result[0]['patient_name'] == "DOE^JANE"

    def test_find_series_returns_series_list(self, client, mock_ae):
        """Test find_series returns series list."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        ds = Dataset()
        ds.StudyInstanceUID = "1.2.3.4.5"
        ds.SeriesInstanceUID = "1.2.3.4.5.1"
        ds.SeriesNumber = "1"
        ds.Modality = "CT"
        ds.SeriesDescription = "HEAD"
        ds.NumberOfSeriesRelatedInstances = "100"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.xavia_dicom import XaviaDICOMClient
        client2 = XaviaDICOMClient()
        result = client2.find_series("1.2.3.4.5")
        
        assert len(result) == 1
        assert result[0]['series_instance_uid'] == "1.2.3.4.5.1"
        assert result[0]['modality'] == "CT"

    def test_find_studies_by_date_range(self, client, mock_ae):
        """Test find_studies_by_date_range queries with date range."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        ds = Dataset()
        ds.StudyInstanceUID = "1.2.3.4.5"
        ds.StudyID = "STUDY001"
        ds.AccessionNumber = "ACC001"
        ds.StudyDescription = "CT HEAD"
        ds.StudyDate = "20240115"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.xavia_dicom import XaviaDICOMClient
        client2 = XaviaDICOMClient()
        result = client2.find_studies_by_date_range("20240101", "20240131")
        
        assert len(result) == 1
        assert result[0]['study_date'] == "20240115"


class TestXaviaClientSingleton:
    """Test XAVIA client singleton functions."""

    def test_get_xavia_client_creates_instance(self):
        """Test get_xavia_client creates singleton."""
        from app.services.xavia_dicom import get_xavia_client, reset_xavia_client
        
        reset_xavia_client()
        client1 = get_xavia_client()
        client2 = get_xavia_client()
        
        assert client1 is client2
        assert client1 is not None

    def test_reset_xavia_client_clears_instance(self):
        """Test reset_xavia_client clears singleton."""
        from app.services.xavia_dicom import get_xavia_client, reset_xavia_client
        
        client1 = get_xavia_client()
        reset_xavia_client()
        client2 = get_xavia_client()
        
        assert client1 is not client2