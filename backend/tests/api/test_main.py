"""Tests for main.py - application startup and configuration."""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi import FastAPI
from fastapi.testclient import TestClient


class TestMainApp:
    """Test main application setup."""

    def test_app_creation(self):
        """Test FastAPI app is created."""
        from app.main import app

        assert app is not None
        assert isinstance(app, FastAPI)
        assert app.title == "RadReport"

    def test_cors_middleware_configured(self):
        """Test CORS middleware is configured."""
        from app.main import app
        from starlette.middleware.cors import CORSMiddleware

        cors_middlewares = [m for m in app.user_middleware if m.cls == CORSMiddleware]
        assert len(cors_middlewares) > 0

    def test_app_version(self):
        """Test app version is set."""
        from app.main import app
        from app.config import get_settings

        settings = get_settings()
        assert app.version == settings.app_version


class TestHealthEndpoints:
    """Test health check endpoints."""

    @pytest.fixture(autouse=True)
    def mock_license_manager(self):
        """Mock license manager to avoid Redis/database calls in tests."""
        mock_license = MagicMock()
        mock_license.get_cached_license_status.return_value = {
            "valid": True,
            "status": "active",
            "message": "Licencia válida",
            "days_remaining": 365,
            "id": "test-id",
            "hospital_name": "Test Hospital",
            "hospital_code": "TEST",
            "expires_at": "2027-12-16T00:00:00",
            "issued_at": "2026-12-16T00:00:00",
            "max_users": 50,
            "max_studies_per_month": 10000,
            "modules_enabled": ["core", "hl7", "dicom", "pwa"],
            "hardware_id": None,
            "license_key": "test-key",
        }

        with patch('app.main.get_license_manager', return_value=mock_license):
            yield mock_license

    def test_health_endpoint(self):
        """Test /health endpoint returns 200."""
        from app.main import app
        client = TestClient(app)

        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"

    def test_health_endpoint_includes_version(self):
        """Test health endpoint includes version."""
        from app.main import app
        client = TestClient(app)

        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "version" in data

    def test_health_endpoint_includes_service_name(self):
        """Test health endpoint includes service name."""
        from app.main import app
        client = TestClient(app)

        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data


class TestRootEndpoint:
    """Test root endpoint."""

    def test_root_returns_info(self):
        """Test root endpoint returns service info."""
        from app.main import app
        client = TestClient(app)

        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert "version" in data
        assert "docs" in data
        assert "health" in data


class TestLifespanEvents:
    """Test application lifespan events."""

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_startup_initializes_db(self):
        """Test startup initializes database."""
        from app.main import lifespan
        from app.database import init_db

        with patch('app.database.init_db', new_callable=AsyncMock) as mock_init:
            with patch('app.main.settings') as mock_settings:
                mock_settings.mwl_enabled = False
                app_mock = MagicMock()
                async with lifespan(app_mock):
                    pass
                mock_init.assert_called_once()

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_shutdown_closes_db(self):
        """Test shutdown closes database."""
        from app.main import lifespan
        from app.database import close_db

        with patch('app.database.close_db', new_callable=AsyncMock) as mock_close:
            with patch('app.main.settings') as mock_settings:
                mock_settings.mwl_enabled = False
                app_mock = MagicMock()
                async with lifespan(app_mock):
                    pass
                mock_close.assert_called_once()

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_startup_initializes_mwl_when_enabled(self):
        """Test startup initializes MWL SCP if enabled."""
        from app.main import lifespan
        from app.services.mwl_scp import start_mwl_scp

        with patch('app.services.mwl_scp.start_mwl_scp') as mock_mwl:
            with patch('app.main.settings') as mock_settings:
                mock_settings.mwl_enabled = True
                mock_settings.mwl_ae_title = "TEST"
                mock_settings.mwl_port = 104
                mock_settings.mwl_bind_address = "0.0.0.0"
                app_mock = MagicMock()
                async with lifespan(app_mock):
                    pass
                mock_mwl.assert_called_once()

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_startup_skips_mwl_when_disabled(self):
        """Test startup skips MWL when disabled."""
        from app.main import lifespan
        from app.services.mwl_scp import start_mwl_scp

        with patch('app.services.mwl_scp.start_mwl_scp') as mock_mwl:
            with patch('app.main.settings') as mock_settings:
                mock_settings.mwl_enabled = False
                app_mock = MagicMock()
                async with lifespan(app_mock):
                    pass
                mock_mwl.assert_not_called()

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_startup_starts_realtime_sync(self):
        """Test startup starts XAVIA real-time sync worker."""
        from app.main import lifespan
        import asyncio

        with patch('asyncio.create_task') as mock_create_task:
            with patch('app.main.settings') as mock_settings:
                mock_settings.mwl_enabled = False
                app_mock = MagicMock()
                async with lifespan(app_mock):
                    pass
                mock_create_task.assert_called()


class TestOpenAPISchema:
    """Test OpenAPI schema generation."""

    def test_openapi_schema_generated(self):
        """Test OpenAPI schema is generated correctly."""
        from app.main import app

        schema = app.openapi()
        assert schema is not None
        assert "openapi" in schema
        assert "info" in schema
        assert schema["info"]["title"] == "RadReport"
        assert "paths" in schema


class TestRouterInclusion:
    """Test all routers are included."""

    def test_all_routers_included(self):
        """Test all API routers are included."""
        from app.main import app
        from app.api.v1 import (
            auth, patients, studies, templates,
            hl7, sync, users, dicom, audit
        )

        # Check that routers have routes
        routers = {
            "auth": auth.router,
            "patients": patients.router,
            "studies": studies.router,
            "templates": templates.router,
            "hl7": hl7.router,
            "sync": sync.router,
            "users": users.router,
            "dicom": dicom.router,
            "audit": audit.router,
        }

        for name, router in routers.items():
            assert len(router.routes) > 0, f"Router {name} has no routes"

        # Check that routers are included in app via _IncludedRouter.include_context
        included_router_prefixes = set()
        for r in app.routes:
            if type(r).__name__ == '_IncludedRouter' and hasattr(r, 'include_context'):
                included_router_prefixes.add(r.include_context.prefix)

        expected_prefixes = {
            "/api/v1/auth",
            "/api/v1/users",
            "/api/v1/patients",
            "/api/v1/studies",
            "/api/v1/templates",
            "/api/v1/hl7",
            "/api/v1/sync",
            "/api/v1/dicom",
            "/api/v1/audit",
        }

        for prefix in expected_prefixes:
            assert prefix in included_router_prefixes, f"Missing router prefix: {prefix} (found: {sorted(included_router_prefixes)})"


class TestMiddlewareConfiguration:
    """Test middleware configuration."""

    def test_cors_allow_origins(self):
        """Test CORS allow origins is configured."""
        from app.main import app
        from starlette.middleware.cors import CORSMiddleware

        cors_middlewares = [m for m in app.user_middleware if m.cls == CORSMiddleware]
        assert len(cors_middlewares) > 0
        cors_mw = cors_middlewares[0]
        # Check CORS options via kwargs
        # In tests, CORS_ALLOWED_ORIGINS is set to ["*"]
        assert cors_mw.kwargs["allow_origins"] == ["*"]
        assert cors_mw.kwargs["allow_credentials"] is True
        # Methods and headers are configured specifically, not wildcard
        assert cors_mw.kwargs["allow_methods"] == ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
        assert cors_mw.kwargs["allow_headers"] == ["Authorization", "Content-Type", "X-Requested-With"]


class TestSettingsIntegration:
    """Test integration with settings."""

    def test_app_uses_settings(self):
        """Test app uses settings for configuration."""
        from app.main import app
        from app.config import get_settings

        settings = get_settings()
        assert app.title == settings.app_name
        assert app.version == settings.app_version
        # debug in FastAPI may differ from settings.debug
        # FastAPI sets debug based on its own logic


class TestExceptionHandlers:
    """Test global exception handlers."""

    def test_404_handler(self):
        """Test 404 returns proper format."""
        from app.main import app
        client = TestClient(app)

        response = client.get("/api/v1/nonexistent")
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data


class TestAppDescription:
    """Test app description."""

    def test_app_description_set(self):
        """Test app description is set."""
        from app.main import app

        assert "Sistema de Reporting Radiológico" in app.description


class TestAuthenticationScheme:
    """Test authentication scheme in OpenAPI."""

    def test_oauth2_scheme_in_openapi(self):
        """Test OAuth2 password bearer scheme in OpenAPI."""
        from app.main import app

        schema = app.openapi()
        components = schema.get("components", {})
        security_schemes = components.get("securitySchemes", {})
        assert "OAuth2PasswordBearer" in security_schemes
        assert security_schemes["OAuth2PasswordBearer"]["type"] == "oauth2"
        assert "password" in security_schemes["OAuth2PasswordBearer"]["flows"]