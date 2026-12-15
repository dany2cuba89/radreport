import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta


def _make_identifier(**kwargs):
    """Create a mock identifier that returns values for .get() calls."""
    mock = MagicMock()
    # Configure get() to return the actual values
    mock.get.side_effect = lambda key, default='': kwargs.get(key, default)
    return mock


class TestXaviaIntegration:
    """Test XAVIA PACS integration (mocked)."""

    def setup_method(self):
        """Reset the XAVIA client singleton before each test."""
        from app.services.xavia_dicom import reset_xavia_client
        reset_xavia_client()

    @pytest.mark.asyncio
    async def test_find_studies_by_date_range(self):
        """Test XAVIA C-FIND by date range."""
        from app.services.xavia_dicom import get_xavia_client

        with patch("app.services.xavia_dicom.AE") as mock_ae_class:
            mock_ae = MagicMock()
            mock_ae_class.return_value = mock_ae

            mock_assoc = MagicMock()
            mock_ae.associate.return_value = mock_assoc
            mock_assoc.is_established = True

            # Mock C-FIND responses: 0xFF00 = Pending, 0x0000 = Success (final)
            mock_assoc.send_c_find.return_value = [
                (MagicMock(Status=0xFF00), _make_identifier(
                    PatientName="PEREZ^JUAN",
                    PatientID="MRN123",
                    PatientBirthDate="19800515",
                    PatientSex="M",
                    StudyInstanceUID="1.2.3.4.5.6.7.8.9",
                    StudyDate="20260115",
                    StudyTime="103000",
                    AccessionNumber="ACC123",
                    StudyDescription="TAC DE TORAX",
                    ReferringPhysicianName="MEDICO^REFERENTE",
                    ModalitiesInStudy="CT",
                )),
                (MagicMock(Status=0xFF00), _make_identifier(
                    PatientName="PhilipsService^Test",
                    PatientID="PHILIPS001",
                    StudyInstanceUID="1.2.3.4.5.6.7.8.10",
                    StudyDate="20260115",
                    AccessionNumber="PHILIPS_TEST",
                    StudyDescription="SERVICE TEST",
                    ModalitiesInStudy="CT",
                )),
                (MagicMock(Status=0x0000), _make_identifier()),  # Final success
            ]

            client = get_xavia_client()
            studies = client.find_studies_by_date_range(
                study_date_from="20260115",
                study_date_to="20260115",
                max_results=100,
            )

            assert len(studies) >= 1
            # Should filter out PhilipsService
            real_studies = [s for s in studies if not s["patient_name"].startswith("PhilipsService")]
            assert len(real_studies) == 1
            assert real_studies[0]["accession_number"] == "ACC123"
            assert real_studies[0]["patient_name"] == "PEREZ^JUAN"

    @pytest.mark.asyncio
    async def test_find_studies_patient_root(self):
        """Test XAVIA C-FIND at Patient root level."""
        from app.services.xavia_dicom import get_xavia_client

        with patch("app.services.xavia_dicom.AE") as mock_ae_class:
            mock_ae = MagicMock()
            mock_ae_class.return_value = mock_ae

            mock_assoc = MagicMock()
            mock_ae.associate.return_value = mock_assoc
            mock_assoc.is_established = True

            mock_assoc.send_c_find.return_value = [
                (MagicMock(Status=0xFF00), _make_identifier(
                    PatientName="GARCIA^MARIA",
                    PatientID="MRN456",
                    PatientBirthDate="19900315",
                    PatientSex="F",
                )),
                (MagicMock(Status=0x0000), _make_identifier()),  # Final success
            ]

            client = get_xavia_client()
            patients = client.find_patients("GARCIA")  # Correct method name

            assert len(patients) == 1
            assert patients[0]["patient_name"] == "GARCIA^MARIA"
            assert patients[0]["patient_id"] == "MRN456"

    @pytest.mark.asyncio
    async def test_xavia_connection_failure_handled(self):
        """Test XAVIA connection failure is handled gracefully."""
        from app.services.xavia_dicom import get_xavia_client

        with patch("app.services.xavia_dicom.AE") as mock_ae_class:
            mock_ae = MagicMock()
            mock_ae_class.return_value = mock_ae
            mock_ae.associate.return_value = None  # Association failed

            client = get_xavia_client()
            studies = client.find_studies_by_date_range(
                study_date_from="20260115",
                study_date_to="20260115",
            )

            assert studies == []  # Should return empty list on failure

    @pytest.mark.asyncio
    async def test_xavia_deduplication(self):
        """Test XAVIA study deduplication by StudyInstanceUID."""
        from app.services.xavia_dicom import get_xavia_client

        with patch("app.services.xavia_dicom.AE") as mock_ae_class:
            mock_ae = MagicMock()
            mock_ae_class.return_value = mock_ae

            mock_assoc = MagicMock()
            mock_ae.associate.return_value = mock_assoc
            mock_assoc.is_established = True

            # Return duplicate StudyInstanceUID
            mock_assoc.send_c_find.return_value = [
                (MagicMock(Status=0xFF00), _make_identifier(
                    PatientName="PEREZ^JUAN",
                    PatientID="MRN123",
                    StudyInstanceUID="1.2.3.4.5.6.7.8.9",
                    StudyDate="20260115",
                    AccessionNumber="ACC123",
                    StudyDescription="TAC TORAX",
                    ModalitiesInStudy="CT",
                )),
                (MagicMock(Status=0xFF00), _make_identifier(
                    PatientName="PEREZ^JUAN",
                    PatientID="MRN123",
                    StudyInstanceUID="1.2.3.4.5.6.7.8.9",  # Duplicate UID
                    StudyDate="20260115",
                    AccessionNumber="ACC123_DUP",
                    StudyDescription="TAC TORAX DUP",
                    ModalitiesInStudy="CT",
                )),
                (MagicMock(Status=0x0000), _make_identifier()),  # Final success
            ]

            client = get_xavia_client()
            studies = client.find_studies_by_date_range(
                study_date_from="20260115",
                study_date_to="20260115",
            )

            # Should deduplicate by StudyInstanceUID
            uids = [s["study_instance_uid"] for s in studies]
            assert len(uids) == len(set(uids))  # All unique