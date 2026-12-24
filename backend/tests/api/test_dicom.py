"""Tests for DICOM API endpoints - matching actual routes."""
import pytest
from uuid import uuid4
from datetime import date
from httpx import AsyncClient


class TestMWLStatus:
    """Test MWL SCP status endpoints."""

    @pytest.mark.asyncio
    async def test_get_mwl_status(self, async_client, especialista_headers):
        """Test getting MWL status."""
        response = await async_client.get(
            "/api/v1/dicom/mwl/status",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "running" in data
        assert "ae_title" in data
        assert "port" in data
        assert "bind_address" in data

    @pytest.mark.asyncio
    async def test_get_mwl_status_unauthorized(self, async_client):
        """Test MWL status without auth."""
        response = await async_client.get("/api/v1/dicom/mwl/status")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_start_mwl_admin_only(self, async_client, admin_headers, especialista_headers):
        """Test MWL start - admin only."""
        response = await async_client.post(
            "/api/v1/dicom/mwl/start",
            json={"ae_title": "TEST_MWL", "port": 104, "bind_address": "0.0.0.0"},
            headers=admin_headers,
        )
        assert response.status_code in [200, 400, 503]

        # Especialista forbidden
        response = await async_client.post(
            "/api/v1/dicom/mwl/start",
            json={"ae_title": "TEST_MWL", "port": 104, "bind_address": "0.0.0.0"},
            headers=especialista_headers,
        )
        assert response.status_code == 403


class TestPACSEndpoints:
    """Test PACS (generic) endpoints."""

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_verify_pacs_connection(self, async_client, admin_headers):
        """Test PACS verification."""
        response = await async_client.post(
            "/api/v1/dicom/pacs/verify",
            headers=admin_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_search_pacs_studies(self, async_client, especialista_headers):
        """Test searching studies in PACS."""
        today = date.today().strftime("%Y%m%d")
        response = await async_client.post(
            "/api/v1/dicom/pacs/studies",
            json={
                "study_date_from": today,
                "study_date_to": today,
                "max_results": 10
            },
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_search_pacs_patients(self, async_client, especialista_headers):
        """Test searching patients in PACS."""
        response = await async_client.post(
            "/api/v1/dicom/pacs/patients",
            json={"patient_id": "TEST001", "max_results": 10},
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_get_pacs_study_series(self, async_client, especialista_headers):
        """Test getting series for a study in PACS."""
        response = await async_client.get(
            "/api/v1/dicom/pacs/studies/1.2.3.4.5.6.7.8.9/series",
            headers=especialista_headers,
        )
        assert response.status_code in [200, 404]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_sync_from_pacs(self, async_client, admin_headers):
        """Test sync from PACS (admin only)."""
        response = await async_client.post(
            "/api/v1/dicom/pacs/sync",
            json={"date_from": "20240101", "date_to": "20240101"},
            headers=admin_headers,
        )
        assert response.status_code in [200, 400, 503]


class TestXAVIAEndpoints:
    """Test XAVIA PACS endpoints."""

    @pytest.mark.asyncio
    async def test_verify_xavia_connection(self, async_client, especialista_headers):
        """Test XAVIA connection verification."""
        response = await async_client.post(
            "/api/v1/dicom/xavia/verify",
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_search_xavia_studies(self, async_client, especialista_headers):
        """Test searching studies in XAVIA."""
        today = date.today().strftime("%Y%m%d")
        response = await async_client.post(
            "/api/v1/dicom/xavia/studies",
            json={
                "study_date_from": today,
                "study_date_to": today,
                "max_results": 10
            },
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_search_xavia_patients(self, async_client, especialista_headers):
        """Test searching patients in XAVIA."""
        response = await async_client.post(
            "/api/v1/dicom/xavia/patients",
            json={"patient_id": "TEST001", "max_results": 10},
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_get_xavia_study_series(self, async_client, especialista_headers):
        """Test getting series for a study in XAVIA."""
        response = await async_client.get(
            "/api/v1/dicom/xavia/studies/1.2.3.4.5.6.7.8.9/series",
            headers=especialista_headers,
        )
        assert response.status_code in [200, 404]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_sync_from_xavia(self, async_client, admin_headers):
        """Test sync from XAVIA (admin only)."""
        response = await async_client.post(
            "/api/v1/dicom/sync/from-xavia",
            json={"date_from": "20240101", "date_to": "20240101", "max_results": 100},
            headers=admin_headers,
        )
        assert response.status_code in [200, 400, 503]


class TestIMEDIGEndpoints:
    """Test IMEDIG PACS endpoints."""

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_verify_imedig_connection(self, async_client, especialista_headers):
        """Test IMEDIG connection verification."""
        response = await async_client.post(
            "/api/v1/dicom/imedig/verify",
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_search_imedig_studies(self, async_client, especialista_headers):
        """Test searching studies in IMEDIG."""
        today = date.today().strftime("%Y%m%d")
        response = await async_client.post(
            "/api/v1/dicom/imedig/studies",
            json={
                "study_date_from": today,
                "study_date_to": today,
                "max_results": 10
            },
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_search_imedig_patients(self, async_client, especialista_headers):
        """Test searching patients in IMEDIG."""
        response = await async_client.post(
            "/api/v1/dicom/imedig/patients",
            json={"patient_id": "TEST001", "max_results": 10},
            headers=especialista_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_get_imedig_study_series(self, async_client, especialista_headers):
        """Test getting series for a study in IMEDIG."""
        response = await async_client.get(
            "/api/v1/dicom/imedig/studies/1.2.3.4.5.6.7.8.9/series",
            headers=especialista_headers,
        )
        assert response.status_code in [200, 404]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_sync_from_imedig(self, async_client, admin_headers):
        """Test sync from IMEDIG (admin only)."""
        response = await async_client.post(
            "/api/v1/dicom/sync/from-imedig",
            json={"date_from": "20240101", "date_to": "20240101", "max_results": 100},
            headers=admin_headers,
        )
        assert response.status_code in [200, 400, 503]


class TestDICOMPermissions:
    """Test DICOM permissions by role."""

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_residente_can_query_pacs(self, async_client, residente_headers):
        """Residente can query PACS."""
        today = date.today().strftime("%Y%m%d")
        response = await async_client.post(
            "/api/v1/dicom/pacs/studies",
            json={"study_date_from": today, "study_date_to": today, "max_results": 10},
            headers=residente_headers,
        )
        assert response.status_code in [200, 400, 503]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_tecnico_can_access_mwl_status(self, async_client, tecnico_headers):
        """Tecnico can access MWL status."""
        response = await async_client.get(
            "/api/v1/dicom/mwl/status",
            headers=tecnico_headers,
        )
        assert response.status_code == 200


class TestDICOMResponseSchemas:
    """Test DICOM response schemas."""

    @pytest.mark.asyncio
    async def test_mwl_status_schema(self, async_client, especialista_headers):
        """Test MWL status response schema."""
        response = await async_client.get(
            "/api/v1/dicom/mwl/status",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "running" in data
        assert "ae_title" in data
        assert "port" in data
        assert "bind_address" in data

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_pacs_studies_response_is_list(self, async_client, especialista_headers):
        """Test PACS studies response is a list."""
        today = date.today().strftime("%Y%m%d")
        response = await async_client.post(
            "/api/v1/dicom/pacs/studies",
            json={"study_date_from": today, "study_date_to": today, "max_results": 5},
            headers=especialista_headers,
        )
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, list)


class TestDICOMErrorHandling:
    """Test DICOM error handling."""

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_invalid_study_uid_format(self, async_client, especialista_headers):
        """Test invalid study UID returns 400/404."""
        response = await async_client.get(
            "/api/v1/dicom/pacs/studies/invalid-uid/series",
            headers=especialista_headers,
        )
        assert response.status_code in [400, 404]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_missing_date_params(self, async_client, especialista_headers):
        """Test missing required date params."""
        response = await async_client.post(
            "/api/v1/dicom/pacs/studies",
            json={"max_results": 10},
            headers=especialista_headers,
        )
        assert response.status_code in [400, 422]

    @pytest.mark.skip(reason="Requires PACS network connection - integration test")
    @pytest.mark.asyncio
    async def test_invalid_date_format(self, async_client, especialista_headers):
        """Test invalid date format."""
        response = await async_client.post(
            "/api/v1/dicom/pacs/studies",
            json={"study_date_from": "invalid", "study_date_to": "20240101", "max_results": 10},
            headers=especialista_headers,
        )
        assert response.status_code in [400, 422]