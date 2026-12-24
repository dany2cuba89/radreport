import pytest


class TestStudiesCRUD:
    """Test studies CRUD operations."""

    @pytest.mark.asyncio
    async def test_create_study(self, async_client, especialista_headers, sample_patient, sample_template):
        """Test creating a study defaults to recibido."""
        study_data = {
            "accession_number": "ACC-NEW-001",
            "patient_id": str(sample_patient.id),
            "modality": "CT",
            "study_description": "TAC de tórax",
            "body_part": "Tórax",
            "priority": 0,
            "template_id": str(sample_template.id),
        }

        response = await async_client.post(
            "/api/v1/studies",
            json=study_data,
            headers=especialista_headers,
        )

        assert response.status_code == 201
        data = response.json()
        assert data["accession_number"] == "ACC-NEW-001"
        assert data["modality"] == "CT"
        assert data["status"] == "recibido"
        assert data["patient_id"] == str(sample_patient.id)

    @pytest.mark.asyncio
    async def test_create_study_duplicate_accession(self, async_client, especialista_headers, sample_study):
        """Test creating study with duplicate accession number fails."""
        study_data = {
            "accession_number": sample_study.accession_number,
            "patient_id": str(sample_study.patient_id),
            "modality": "CT",
        }

        response = await async_client.post(
            "/api/v1/studies",
            json=study_data,
            headers=especialista_headers,
        )

        assert response.status_code == 400
        assert "ya existe" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_study(self, async_client, especialista_headers, sample_study):
        """Test getting a study by ID."""
        response = await async_client.get(
            f"/api/v1/studies/{sample_study.id}",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(sample_study.id)
        assert data["accession_number"] == sample_study.accession_number
        assert data["status"] == "recibido"

    @pytest.mark.asyncio
    async def test_list_studies_pagination(self, async_client, especialista_headers):
        """Test listing studies with pagination."""
        response = await async_client.get(
            "/api/v1/studies?limit=10&skip=0",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert isinstance(data["items"], list)


class TestStudiesWorkflow:
    """Test the 3-state study workflow: recibido -> revisado -> aprobado."""

    @pytest.mark.asyncio
    async def test_study_workflow_all_transitions(self, async_client, especialista_headers, sample_study):
        """Test complete workflow: recibido -> revisado -> aprobado."""
        study_id = str(sample_study.id)

        # 1. recibido -> revisado (author writes report and marks as reviewed)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado", "report_text": "Reporte completo del residente"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "revisado"
        assert response.json()["author_signed_at"] is not None

        # 2. revisado -> aprobado (specialist approves)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "aprobado"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "aprobado"
        assert response.json()["reviewer_signed_at"] is not None

    @pytest.mark.asyncio
    async def test_study_workflow_requires_report(self, async_client, especialista_headers, sample_study):
        """Cannot mark revisado/aprobado without a report."""
        study_id = str(sample_study.id)

        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado"},
            headers=especialista_headers,
        )
        assert response.status_code == 400

        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "aprobado"},
            headers=especialista_headers,
        )
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_study_sign_auto_on_revisado(self, async_client, especialista_headers, sample_study):
        """Test author_signed_at auto-set on recibido -> revisado."""
        study_id = str(sample_study.id)

        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado", "report_text": "Reporte para aprobar"},
            headers=especialista_headers,
        )

        assert response.status_code == 200
        assert response.json()["status"] == "revisado"
        assert response.json()["author_signed_at"] is not None

    @pytest.mark.asyncio
    async def test_study_sign_auto_on_aprobado(self, async_client, especialista_headers, sample_study):
        """Test reviewer signature auto-created on revisado -> aprobado."""
        study_id = str(sample_study.id)

        await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado", "report_text": "Reporte"},
            headers=especialista_headers,
        )
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "aprobado"},
            headers=especialista_headers,
        )

        assert response.status_code == 200
        assert response.json()["status"] == "aprobado"
        assert response.json()["reviewer_signed_at"] is not None

    @pytest.mark.asyncio
    async def test_return_to_recibido_with_notes(self, async_client, especialista_headers, sample_study):
        """Specialist can return a revisado study to recibido with observations."""
        study_id = str(sample_study.id)
        await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado", "report_text": "Reporte inicial"},
            headers=especialista_headers,
        )
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "recibido", "review_notes": "Falta detallar hallazgo"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "recibido"
        assert response.json()["review_notes"] == "Falta detallar hallazgo"

        # Reenviar a revisado limpia las observaciones
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado", "report_text": "Reporte corregido"},
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["review_notes"] is None

    @pytest.mark.asyncio
    async def test_unapprove_returns_to_revisado(self, async_client, especialista_headers, sample_study):
        """Signing specialist can undo approval (aprobado -> revisado)."""
        study_id = str(sample_study.id)
        await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado", "report_text": "Reporte"},
            headers=especialista_headers,
        )
        await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "aprobado"},
            headers=especialista_headers,
        )
        response = await async_client.post(
            f"/api/v1/studies/{study_id}/unsign",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "revisado"


class TestStudiesPermissions:
    """Test study access permissions."""

    @pytest.mark.asyncio
    async def test_residente_cannot_approve_study(self, async_client, residente_headers, sample_study):
        """Residente cannot approve studies."""
        study_id = str(sample_study.id)
        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "aprobado", "report_text": "Reporte"},
            headers=residente_headers,
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_tecnico_cannot_change_status(self, async_client, tecnico_headers, sample_study):
        """Técnico cannot change status of a study authored by someone else."""
        study_id = str(sample_study.id)

        response = await async_client.patch(
            f"/api/v1/studies/{study_id}",
            json={"status": "revisado", "report_text": "Reporte"},
            headers=tecnico_headers,
        )

        assert response.status_code == 403
