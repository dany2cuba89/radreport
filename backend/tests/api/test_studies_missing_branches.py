"""Tests for current Studies API workflow and uncovered branches."""
import pytest
from uuid import uuid4


class TestStudiesMissingBranches:
    @pytest.mark.asyncio
    async def test_list_studies_reviewer_filter(self, async_client, especialista_headers, sample_study):
        response = await async_client.get(
            f"/api/v1/studies?reviewer_id={sample_study.reviewer_id or uuid4()}",
            headers=especialista_headers,
        )
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_list_studies_my_studies_filter(self, async_client, especialista_headers, sample_study):
        response = await async_client.get(
            "/api/v1/studies?my_studies=true",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert all(item["author_id"] == str(sample_study.author_id) for item in response.json()["items"])

    @pytest.mark.asyncio
    async def test_create_study_duplicate_study_instance_uid(
        self, async_client, especialista_headers, sample_patient, sample_template, sample_study
    ):
        study_data = {
            "accession_number": f"CREATE{uuid4().hex[:6].upper()}",
            "study_instance_uid": sample_study.study_instance_uid,
            "patient_id": str(sample_patient.id),
            "template_id": str(sample_template.id),
            "modality": "CT",
            "study_date": "2024-01-15T10:30:00",
            "study_time": "103000",
            "study_description": "Duplicate UID test",
            "body_part": "HEAD",
            "status": "recibido",
        }
        response = await async_client.post("/api/v1/studies", json=study_data, headers=especialista_headers)
        assert response.status_code == 400
        assert "study instance uid" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_update_study_not_found(self, async_client, especialista_headers):
        response = await async_client.patch(
            f"/api/v1/studies/{uuid4()}", json={"study_description": "Updated"}, headers=especialista_headers
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_study_forbidden_non_author(self, async_client, residente_headers, sample_study):
        response = await async_client.patch(
            f"/api/v1/studies/{sample_study.id}",
            json={"status": "revisado", "report_text": "No autorizado"},
            headers=residente_headers,
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_received_to_reviewed_records_author_signature(
        self, async_client, especialista_headers, sample_study
    ):
        response = await async_client.patch(
            f"/api/v1/studies/{sample_study.id}",
            json={"status": "revisado", "report_text": "Informe de prueba"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "revisado"
        assert data["author_signed_at"] is not None

    @pytest.mark.asyncio
    async def test_reviewed_to_approved_records_reviewer_signature(
        self, async_client, especialista_headers, sample_study
    ):
        response = await async_client.patch(
            f"/api/v1/studies/{sample_study.id}",
            json={"status": "revisado", "report_text": "Informe de prueba"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        response = await async_client.post(
            f"/api/v1/studies/{sample_study.id}/sign", headers=especialista_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "aprobado"
        assert data["reviewer_signed_at"] is not None
        assert data["reviewer_id"] is not None

    @pytest.mark.asyncio
    async def test_resident_cannot_approve(self, async_client, residente_headers, sample_study):
        response = await async_client.post(
            f"/api/v1/studies/{sample_study.id}/sign", headers=residente_headers
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_invalid_approved_to_received_transition(
        self, async_client, especialista_headers, signed_study
    ):
        response = await async_client.patch(
            f"/api/v1/studies/{signed_study.id}",
            json={"status": "recibido"},
            headers=especialista_headers,
        )
        assert response.status_code == 400
        assert "transición" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_sign_requires_report(self, async_client, especialista_headers, sample_study):
        response = await async_client.post(
            f"/api/v1/studies/{sample_study.id}/sign", headers=especialista_headers
        )
        assert response.status_code == 400
        assert "informe" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_unsign_approved_study_returns_to_reviewed(
        self, async_client, especialista_headers, signed_study
    ):
        response = await async_client.post(
            f"/api/v1/studies/{signed_study.id}/unsign", headers=especialista_headers
        )
        assert response.status_code == 200
        assert response.json()["status"] == "revisado"
        assert response.json()["reviewer_signed_at"] is None

    @pytest.mark.asyncio
    async def test_specialist_returns_reviewed_study_to_received(
        self, async_client, especialista_headers, sample_study
    ):
        response = await async_client.patch(
            f"/api/v1/studies/{sample_study.id}",
            json={"status": "revisado", "report_text": "Informe para revisión"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        response = await async_client.patch(
            f"/api/v1/studies/{sample_study.id}",
            json={"status": "recibido", "review_notes": "Corregir hallazgos"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "recibido"
        assert response.json()["review_notes"] == "Corregir hallazgos"

    @pytest.mark.asyncio
    async def test_delete_study_not_found(self, async_client, admin_headers):
        response = await async_client.delete(f"/api/v1/studies/{uuid4()}", headers=admin_headers)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_pdf_not_found(self, async_client, especialista_headers):
        response = await async_client.get(f"/api/v1/studies/{uuid4()}/pdf", headers=especialista_headers)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_pdf_forbidden_until_approved(self, async_client, especialista_headers, sample_study):
        response = await async_client.get(f"/api/v1/studies/{sample_study.id}/pdf", headers=especialista_headers)
        assert response.status_code == 403
        assert "aprobado" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_pdf_allowed_for_approved_study(self, async_client, especialista_headers, signed_study):
        response = await async_client.get(
            f"/api/v1/studies/{signed_study.id}/pdf", headers=especialista_headers
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
