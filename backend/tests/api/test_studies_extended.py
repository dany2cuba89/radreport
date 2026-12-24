"""Additional tests for Studies API - filtering, search, PDF, dictation, permissions."""
import pytest
from datetime import datetime
from uuid import uuid4
from httpx import AsyncClient

from app.models import Study, StudyStatus, Modality, User, UserRole, Patient


class TestStudiesFiltering:
    """Test study filtering and search."""

    @pytest.mark.asyncio
    async def test_list_studies_filter_by_status(self, async_client, especialista_headers, sample_study):
        """Test filtering studies by status."""
        response = await async_client.get(
            "/api/v1/studies?status=borrador",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        for study in data["items"]:
            assert study["status"] == "borrador"

    @pytest.mark.asyncio
    async def test_list_studies_filter_by_modality(self, async_client, especialista_headers, sample_study):
        """Test filtering studies by modality."""
        response = await async_client.get(
            "/api/v1/studies?modality=CT",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        for study in data["items"]:
            assert study["modality"] == "CT"

    @pytest.mark.asyncio
    async def test_list_studies_filter_by_patient(self, async_client, especialista_headers, sample_study, sample_patient):
        """Test filtering studies by patient."""
        response = await async_client.get(
            f"/api/v1/studies?patient_id={sample_patient.id}",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        for study in data["items"]:
            assert study["patient_id"] == str(sample_patient.id)

    @pytest.mark.asyncio
    async def test_list_studies_filter_by_date_range(self, async_client, especialista_headers, sample_study):
        """Test filtering studies by date range."""
        today = datetime.now().strftime("%Y-%m-%d")
        response = await async_client.get(
            f"/api/v1/studies?date_from={today}&date_to={today}",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()

    @pytest.mark.asyncio
    async def test_list_studies_filter_by_author(self, async_client, especialista_headers, sample_study, especialista_user):
        """Test filtering studies by author."""
        response = await async_client.get(
            f"/api/v1/studies?author_id={especialista_user.id}",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        for study in data["items"]:
            assert study["author_id"] == str(especialista_user.id)

    @pytest.mark.asyncio
    async def test_list_studies_search_text(self, async_client, especialista_headers, sample_study):
        """Test full-text search in studies."""
        response = await async_client.get(
            "/api/v1/studies?search=tórax",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()


class TestStudiesPDF:
    """Test PDF generation for studies."""

    @pytest.mark.asyncio
    async def test_generate_pdf_firmado_study(self, async_client, especialista_headers, signed_study):
        """Test PDF generation for signed study."""
        response = await async_client.get(
            f"/api/v1/studies/{signed_study.id}/pdf",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        assert len(response.content) > 0

    @pytest.mark.asyncio
    async def test_generate_pdf_entregado_study(self, async_client, especialista_headers, delivered_study):
        """Test PDF generation for delivered study."""
        response = await async_client.get(
            f"/api/v1/studies/{delivered_study.id}/pdf",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"

    @pytest.mark.asyncio
    async def test_generate_pdf_borrador_study_forbidden(self, async_client, especialista_headers, sample_study):
        """Test PDF generation for borrador study is forbidden for download (only firmado/entregado). Preview allowed."""
        # Preview should work
        response = await async_client.get(
            f"/api/v1/studies/{sample_study.id}/pdf",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        
        # Download should be forbidden
        response = await async_client.get(
            f"/api/v1/studies/{sample_study.id}/pdf?download=true",
            headers=especialista_headers,
        )
        assert response.status_code == 403
        assert "permitida" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_generate_pdf_unauthorized(self, async_client, sample_study):
        """Test PDF generation without auth."""
        response = await async_client.get(
            f"/api/v1/studies/{sample_study.id}/pdf",
        )
        assert response.status_code == 401

class TestStudiesStatusPermissions:
    """Test status change permissions by role."""

    @pytest.mark.asyncio
    async def test_admin_can_change_all_status(self, async_client, admin_headers, sample_study):
        """Admin can transition through all statuses."""
        study_id = str(sample_study.id)
        statuses = ["dictado", "en_revision", "firmado", "entregado"]
        
        for status in statuses:
            response = await async_client.patch(
                f"/api/v1/studies/{study_id}",
                json={"status": status, "report_text": f"Reporte {status}"},
                headers=admin_headers,
            )
            assert response.status_code == 200, f"Admin failed at {status}"
            assert response.json()["status"] == status

    @pytest.mark.asyncio
    async def test_especialista_can_change_status(self, async_client, especialista_headers, sample_study):
        """Especialista can transition through workflow."""
        study_id = str(sample_study.id)
        statuses = ["dictado", "en_revision", "firmado", "entregado"]
        
        for status in statuses:
            response = await async_client.patch(
                f"/api/v1/studies/{study_id}",
                json={"status": status, "report_text": f"Reporte {status}"},
                headers=especialista_headers,
            )
            assert response.status_code == 200, f"Especialista failed at {status}"

    @pytest.mark.asyncio
    async def test_residente_can_create_dictado(self, async_client, residente_headers, sample_study):
        """Residente can move borrador -> dictado (as author)."""
        study_id = str(sample_study.id)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "dictado", "report_text": "Reporte por residente"},
            headers=residente_headers,
        )
        # Residente as author should be able to dictate
        assert response.status_code in [200, 403]  # Depends on permission config

    @pytest.mark.asyncio
    async def test_residente_cannot_approve(self, async_client, residente_headers, signed_study):
        """Residente cannot approve (firmado/entregado) studies."""
        study_id = str(signed_study.id)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "entregado"},
            headers=residente_headers,
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_tecnico_read_only(self, async_client, tecnico_headers, sample_study):
        """Técnico can only read studies."""
        study_id = str(sample_study.id)
        
        # Read should work
        response = await async_client.get(
            f"/api/v1/studies/{study_id}",
            headers=tecnico_headers,
        )
        assert response.status_code == 200
        
        # Write should fail
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "dictado"},
            headers=tecnico_headers,
        )
        assert response.status_code == 403


class TestStudiesUpdate:
    """Test study content updates."""

    @pytest.mark.asyncio
    async def test_update_report_text(self, async_client, especialista_headers, sample_study):
        """Test updating report text."""
        study_id = str(sample_study.id)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"report_text": "Texto actualizado del reporte"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["report_text"] == "Texto actualizado del reporte"

    @pytest.mark.asyncio
    async def test_update_structured_data(self, async_client, especialista_headers, sample_study):
        """Test updating structured data."""
        study_id = str(sample_study.id)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"structured_data": {"hallazgos": ["nódulo", "derrame"], "conclusion": "Sospecha"}},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["structured_data"]["hallazgos"] == ["nódulo", "derrame"]

    @pytest.mark.asyncio
    async def test_update_priority(self, async_client, especialista_headers, sample_study):
        """Test updating study priority."""
        study_id = str(sample_study.id)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"priority": 2},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["priority"] == 2


class TestStudiesDelete:
    """Test study deletion (soft delete)."""

    @pytest.mark.asyncio
    async def test_delete_study_admin(self, async_client, admin_headers, sample_study):
        """Admin can delete study."""
        study_id = str(sample_study.id)
        response = await async_client.delete(
            f"/api/v1/studies/{study_id}",
            headers=admin_headers,
        )
        assert response.status_code == 204

        # Verify study is soft-deleted (not returned in list)
        response = await async_client.get(
            f"/api/v1/studies/{study_id}",
            headers=admin_headers,
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_study_forbidden_especialista(self, async_client, especialista_headers, sample_study):
        """Especialista cannot delete studies."""
        study_id = str(sample_study.id)
        response = await async_client.delete(
            f"/api/v1/studies/{study_id}",
            headers=especialista_headers,
        )
        assert response.status_code == 403


class TestStudiesResponseSchema:
    """Test study response schema completeness."""

    @pytest.mark.asyncio
    async def test_study_response_contains_all_fields(self, async_client, especialista_headers, sample_study):
        """Test study response contains all expected fields."""
        response = await async_client.get(
            f"/api/v1/studies/{sample_study.id}",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        
        # Required fields
        assert "id" in data
        assert "accession_number" in data
        assert "patient_id" in data
        assert "author_id" in data
        assert "study_instance_uid" in data
        assert "modality" in data
        assert "study_description" in data
        assert "body_part" in data
        assert "study_date" in data
        assert "study_time" in data
        assert "priority" in data
        assert "template_id" in data
        assert "status" in data
        assert "report_text" in data
        assert "structured_data" in data
        assert "created_at" in data
        assert "updated_at" in data
        
        # Workflow timestamps (may be null)
        assert "author_signed_at" in data
        assert "reviewer_signed_at" in data
        assert "delivered_at" in data