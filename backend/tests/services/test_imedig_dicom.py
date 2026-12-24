"""Tests for IMEDIG DICOM service."""
import pytest
from unittest.mock import Mock, MagicMock, patch
from pydicom.dataset import Dataset


class TestImedigDICOMClient:
    """Test ImedigDICOMClient class."""

    @pytest.fixture
    def mock_ae(self):
        """Mock pynetdicom AE."""
        with patch('app.services.imedig_dicom.AE') as mock_ae_class:
            mock_ae = MagicMock()
            mock_ae_class.return_value = mock_ae
            yield mock_ae

    @pytest.fixture
    def client(self, mock_ae):
        """Create client with mocked AE."""
        from app.services.imedig_dicom import ImedigDICOMClient
        client = ImedigDICOMClient(
            calling_ae="TEST_SCU",
            called_ae="TEST_IMEDIG",
            host="127.0.0.1",
            port=104,
        )
        return client

    def test_init_sets_attributes(self, mock_ae):
        """Test initialization sets correct attributes."""
        from app.services.imedig_dicom import ImedigDICOMClient
        client = ImedigDICOMClient(
            calling_ae="RADREPORT_SCU",
            called_ae="IMEDIG",
            host="172.16.1.8",
            port=104,
        )
        assert client.calling_ae == "RADREPORT_SCU"
        assert client.called_ae == "IMEDIG"
        assert client.host == "172.16.1.8"
        assert client.port == 104

    def test_create_ae_adds_contexts(self, mock_ae):
        """Test _create_ae adds required presentation contexts."""
        from app.services.imedig_dicom import ImedigDICOMClient
        client = ImedigDICOMClient()
        
        mock_ae.add_requested_context.assert_called()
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
        mock_assoc.send_c_echo.assert_called_once()
        mock_assoc.release.assert_called_once()

    def test_verify_returns_false_on_failure(self, client, mock_ae):
        """Test verify returns False when association fails."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = False
        mock_ae.associate.return_value = mock_assoc
        
        result = client.verify()
        
        assert result is False

    def test_find_studies_returns_empty_on_assoc_failure(self, client, mock_ae):
        """Test find_studies returns empty list when association fails."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = False
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.imedig_dicom import ImedigDICOMClient
        client2 = ImedigDICOMClient()
        result = client2.find_studies()
        
        assert result == []

    def test_find_studies_deduplicates(self, client, mock_ae):
        """Test find_studies deduplicates by StudyInstanceUID."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        ds1 = Dataset()
        ds1.StudyInstanceUID = "1.2.3.4.5"
        ds1.StudyID = "STUDY001"
        ds1.AccessionNumber = "ACC001"
        
        ds2 = Dataset()
        ds2.StudyInstanceUID = "1.2.3.4.5"  # Duplicate
        ds2.StudyID = "STUDY002"
        
        ds3 = Dataset()
        ds3.StudyInstanceUID = "1.2.3.4.6"
        ds3.StudyID = "STUDY003"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds1),
            (MagicMock(Status=0xFF00), ds2),
            (MagicMock(Status=0xFF00), ds3),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.imedig_dicom import ImedigDICOMClient
        client2 = ImedigDICOMClient()
        result = client2.find_studies()
        
        assert len(result) == 2
        assert result[0]['study_instance_uid'] == "1.2.3.4.5"
        assert result[1]['study_instance_uid'] == "1.2.3.4.6"

    def test_find_patients(self, client, mock_ae):
        """Test find_patients returns patient list."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        ds = Dataset()
        ds.PatientName = "PEREZ^MARIA"
        ds.PatientID = "MRN789"
        ds.PatientBirthDate = "19750515"
        ds.PatientSex = "F"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.imedig_dicom import ImedigDICOMClient
        client2 = ImedigDICOMClient()
        result = client2.find_patients(patient_id="MRN789")
        
        assert len(result) == 1
        assert result[0]['patient_id'] == "MRN789"

    def test_find_series(self, client, mock_ae):
        """Test find_series returns series list."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        ds = Dataset()
        ds.StudyInstanceUID = "1.2.3.4.5"
        ds.SeriesInstanceUID = "1.2.3.4.5.1"
        ds.SeriesNumber = "2"
        ds.Modality = "MR"
        ds.SeriesDescription = "BRAIN"
        ds.NumberOfSeriesRelatedInstances = "50"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.imedig_dicom import ImedigDICOMClient
        client2 = ImedigDICOMClient()
        result = client2.find_series("1.2.3.4.5")
        
        assert len(result) == 1
        assert result[0]['modality'] == "MR"

    def test_find_studies_by_date_range(self, client, mock_ae):
        """Test find_studies_by_date_range."""
        mock_assoc = MagicMock()
        mock_assoc.is_established = True
        
        ds = Dataset()
        ds.StudyInstanceUID = "1.2.3.4.5"
        ds.StudyID = "STUDY001"
        ds.StudyDate = "20240215"
        
        mock_assoc.send_c_find.return_value = [
            (MagicMock(Status=0xFF00), ds),
            (MagicMock(Status=0x0000), Dataset()),
        ]
        mock_ae.associate.return_value = mock_assoc
        
        from app.services.imedig_dicom import ImedigDICOMClient
        client2 = ImedigDICOMClient()
        result = client2.find_studies_by_date_range("20240201", "20240228")
        
        assert len(result) == 1
        assert result[0]['study_date'] == "20240215"


class TestImedigClientSingleton:
    """Test IMEDIG client singleton functions."""

    def test_get_imedig_client_creates_instance(self):
        """Test get_imedig_client creates singleton."""
        from app.services.imedig_dicom import get_imedig_client
        
        # Reset first
        import app.services.imedig_dicom as imedig_module
        imedig_module._imedig_client = None
        
        client1 = get_imedig_client()
        client2 = get_imedig_client()
        
        assert client1 is client2
        assert client1 is not None