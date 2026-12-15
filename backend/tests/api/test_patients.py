import pytest
from datetime import datetime
from httpx import AsyncClient

from app.models import Patient, User, UserRole


class TestPatientsCRUD:
    """Test patients CRUD operations."""

    @pytest.mark.asyncio
    async def test_create_patient(self, async_client, especialista_headers):
        """Test creating a patient."""
        patient_data = {
            "mrn": "MRN-NEW-001",
            "ci": "87654321",
            "first_name": "María",
            "last_name": "García",
            "birth_date": "1990-03-15",
            "sex": "F",
            "phone": "555-5678",
            "address": "Av. Principal 456",
        }

        response = await async_client.post(
            "/api/v1/patients",
            json=patient_data,
            headers=especialista_headers,
        )

        assert response.status_code == 201
        data = response.json()
        assert data["mrn"] == "MRN-NEW-001"
        assert data["ci"] == "87654321"
        assert data["first_name"] == "María"
        assert data["last_name"] == "García"
        assert data["sex"] == "F"

    @pytest.mark.asyncio
    async def test_create_patient_duplicate_mrn_fails(self, async_client, especialista_headers, sample_patient):
        """Test creating patient with duplicate MRN fails."""
        patient_data = {
            "mrn": sample_patient.mrn,
            "first_name": "Otro",
            "last_name": "Paciente",
        }

        response = await async_client.post(
            "/api/v1/patients",
            json=patient_data,
            headers=especialista_headers,
        )

        assert response.status_code == 400
        assert "mrn" in response.json()["detail"].lower() or "ya existe" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_create_patient_duplicate_ci_fails(self, async_client, especialista_headers, sample_patient):
        """Test creating patient with duplicate CI fails."""
        patient_data = {
            "mrn": "MRN-OTHER-001",
            "ci": sample_patient.ci,
            "first_name": "Otro",
            "last_name": "Paciente",
        }

        response = await async_client.post(
            "/api/v1/patients",
            json=patient_data,
            headers=especialista_headers,
        )

        assert response.status_code == 400
        assert "ci" in response.json()["detail"].lower() or "ya existe" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_patient(self, async_client, especialista_headers, sample_patient):
        """Test getting a patient by ID."""
        response = await async_client.get(
            f"/api/v1/patients/{sample_patient.id}",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(sample_patient.id)
        assert data["mrn"] == sample_patient.mrn

    @pytest.mark.asyncio
    async def test_get_patient_by_mrn(self, async_client, especialista_headers, sample_patient):
        """Test getting patient by MRN."""
        response = await async_client.get(
            f"/api/v1/patients/mrn/{sample_patient.mrn}",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["mrn"] == sample_patient.mrn

    @pytest.mark.asyncio
    async def test_search_patients(self, async_client, especialista_headers, sample_patient):
        """Test searching patients."""
        response = await async_client.get(
            f"/api/v1/patients?search={sample_patient.last_name}",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 1
        assert any(p["id"] == str(sample_patient.id) for p in data["items"])

    @pytest.mark.asyncio
    async def test_update_patient(self, async_client, especialista_headers, sample_patient):
        """Test updating a patient."""
        update_data = {
            "phone": "555-9999",
            "address": "Nueva dirección 789",
        }

        response = await async_client.patch(
            f"/api/v1/patients/{sample_patient.id}",
            json=update_data,
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["phone"] == "555-9999"
        assert data["address"] == "Nueva dirección 789"

    @pytest.mark.asyncio
    async def test_list_patients_pagination(self, async_client, especialista_headers):
        """Test listing patients with pagination."""
        response = await async_client.get(
            "/api/v1/patients?limit=5&skip=0",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert isinstance(data["items"], list)


class TestPatientsPermissions:
    """Test patient access permissions."""

    @pytest.mark.asyncio
    async def test_tecnico_can_create_patient(self, async_client, tecnico_headers):
        """Técnico can create patients."""
        patient_data = {
            "mrn": "MRN-TEC-001",
            "first_name": "Paciente",
            "last_name": "Técnico",
        }

        response = await async_client.post(
            "/api/v1/patients",
            json=patient_data,
            headers=tecnico_headers,
        )

        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_admin_can_delete_patient(self, async_client, admin_headers, sample_patient):
        """Admin can delete patients."""
        response = await async_client.delete(
            f"/api/v1/patients/{sample_patient.id}",
            headers=admin_headers,
        )

        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_residente_cannot_delete_patient(self, async_client, residente_headers, sample_patient):
        """Residente cannot delete patients."""
        response = await async_client.delete(
            f"/api/v1/patients/{sample_patient.id}",
            headers=residente_headers,
        )

        assert response.status_code == 403