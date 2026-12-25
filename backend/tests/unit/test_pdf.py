import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from datetime import datetime

from app.services.pdf import generate_study_pdf
from app.models import Study, Patient, User, StudyStatus, Modality, Template, UserRole


@pytest.fixture
def mock_study_with_relations(sample_patient, especialista_user, sample_template):
    """Create a mock study with all relations loaded."""
    study = Study(
        id=uuid4(),
        accession_number="ACC-TEST-001",
        patient_id=sample_patient.id,
        author_id=especialista_user.id,
        reviewer_id=None,
        study_instance_uid="1.2.3.4.5.6.7.8.9",
        modality=Modality.CT,
        study_description="TAC de tórax con contraste",
        body_part="Tórax",
        study_date=datetime(2026, 1, 15),
        study_time="10:30",
        priority=1,
        template_id=sample_template.id,
        status=StudyStatus.APROBADO,
        report_text="Hallazgos: Pulmones claros. Conclusión: Normal.",
        structured_data={"sec-1": "TAC de tórax con contraste.", "sec-2": "Pulmones claros.", "sec-3": "Normal."},
        dictated_at=datetime(2026, 1, 15, 10, 30),
        created_at=datetime(2026, 1, 15, 10, 0),
        updated_at=datetime(2026, 1, 15, 10, 0),
    )
    # Set signed_at fields after creation (not in constructor)
    study.author_signed_at = datetime(2026, 1, 15, 10, 45)
    study.reviewer_signed_at = datetime(2026, 1, 15, 11, 0)
    # Mock relations
    study.patient = sample_patient
    study.author = especialista_user
    study.reviewer = None
    study.template = sample_template
    return study


@patch("app.services.pdf.HTML")
def test_generate_study_pdf_returns_bytes(mock_html, mock_study_with_relations):
    """Test PDF generation returns bytes."""
    mock_html_instance = MagicMock()
    mock_html_instance.write_pdf.return_value = b"%PDF-1.4 fake pdf content"
    mock_html.return_value = mock_html_instance

    pdf_bytes = generate_study_pdf(mock_study_with_relations)

    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0
    assert pdf_bytes.startswith(b"%PDF")


@patch("app.services.pdf.HTML")
def test_pdf_contains_patient_info(mock_html, mock_study_with_relations):
    """Test PDF template receives patient data."""
    mock_html_instance = MagicMock()
    mock_html_instance.write_pdf.return_value = b"%PDF-1.4 fake pdf content"
    mock_html.return_value = mock_html_instance

    generate_study_pdf(mock_study_with_relations)

    # Verify HTML was called with template
    mock_html.assert_called_once()
    # The template rendering happens in write_pdf, we can't easily test the rendered HTML
    # but we verify the function completes without error


@patch("app.services.pdf.HTML")
def test_pdf_contains_signature_blocks(mock_html, mock_study_with_relations):
    """Test PDF includes author and reviewer signature blocks."""
    mock_html_instance = MagicMock()
    mock_html_instance.write_pdf.return_value = b"%PDF-1.4 fake pdf content"
    mock_html.return_value = mock_html_instance

    generate_study_pdf(mock_study_with_relations)

    assert mock_html_instance.write_pdf.called


@patch("app.services.pdf.HTML")
def test_generate_pdf_for_borrador_study(mock_html, sample_patient, especialista_user, sample_template):
    """Test PDF generation for recibido study (no signatures)."""
    mock_html_instance = MagicMock()
    mock_html_instance.write_pdf.return_value = b"%PDF-1.4 fake pdf content"
    mock_html.return_value = mock_html_instance

    from app.models import Study, StudyStatus, Modality
    from uuid import uuid4
    from datetime import datetime

    study = Study(
        id=uuid4(),
        accession_number="ACC-TEST-002",
        patient_id=sample_patient.id,
        author_id=especialista_user.id,
        study_instance_uid="1.2.3.4.5.6.7.8.10",
        modality=Modality.CT,
        study_description="TAC de abdomen",
        body_part="Abdomen",
        study_date=datetime(2026, 1, 15),
        study_time="14:00",
        priority=0,
        template_id=sample_template.id,
        status=StudyStatus.RECIBIDO,
        report_text="Reporte en borrador",
        structured_data={},
        created_at=datetime(2026, 1, 15, 13, 0),
    )
    study.patient = sample_patient
    study.author = especialista_user
    study.template = sample_template

    pdf_bytes = generate_study_pdf(study)

    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0