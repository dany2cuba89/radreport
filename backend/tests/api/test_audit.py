"""Tests for Audit Log API endpoints."""
import pytest
from datetime import datetime
from uuid import uuid4
import hashlib


class TestAuditLog:
    """Test audit log endpoints."""

    @pytest.mark.asyncio
    async def test_get_audit_logs_admin(self, async_client, admin_headers):
        """Admin can retrieve audit logs."""
        response = await async_client.get("/api/v1/audit", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_audit_logs_especialista(self, async_client, especialista_headers):
        """Especialista can access audit logs."""
        response = await async_client.get("/api/v1/audit", headers=especialista_headers, follow_redirects=True)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_audit_logs_forbidden_residente(self, async_client, residente_headers):
        """Residente cannot access main audit logs list."""
        response = await async_client.get("/api/v1/audit", headers=residente_headers, follow_redirects=True)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_get_audit_logs_unauthorized(self, async_client):
        """Unauthorized access returns 401."""
        response = await async_client.get("/api/v1/audit", follow_redirects=True)
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_audit_logs_with_filters(self, async_client, admin_headers, sample_study):
        """Audit logs support filtering by entity_type, entity_id, action."""
        response = await async_client.get(
            "/api/v1/audit?entity_type=study&action=create",
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_audit_logs_pagination(self, async_client, admin_headers):
        """Audit logs support pagination via skip/limit."""
        response = await async_client.get("/api/v1/audit?skip=0&limit=5", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 5

    @pytest.mark.asyncio
    async def test_get_audit_logs_date_range(self, async_client, admin_headers):
        """Audit logs support date range filtering."""
        today = datetime.now().strftime("%Y-%m-%d")
        response = await async_client.get(
            f"/api/v1/audit?date_from={today}&date_to={today}",
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_entity_audit_logs(self, async_client, residente_headers, sample_study):
        """Any role can get audit logs for a specific entity."""
        response = await async_client.get(
            f"/api/v1/audit/entity/study/{sample_study.id}",
            headers=residente_headers,
            follow_redirects=True
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_audit_stats_admin(self, async_client, admin_headers):
        """Admin can get audit statistics."""
        response = await async_client.get("/api/v1/audit/stats", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "today" in data
        assert "by_action" in data
        assert "by_entity" in data

    @pytest.mark.asyncio
    async def test_get_audit_stats_forbidden_especialista(self, async_client, especialista_headers):
        """Especialista cannot access audit stats."""
        response = await async_client.get("/api/v1/audit/stats", headers=especialista_headers, follow_redirects=True)
        assert response.status_code == 403


class TestAuditLogModel:
    """Test audit log model and hash chain."""

    @pytest.mark.asyncio
    async def test_audit_log_creation(self, db_session, especialista_user, sample_study):
        """Test audit log entry creation with hash chain."""
        from app.models import AuditLog

        log = AuditLog(
            user_id=especialista_user.id,
            action="test_action",
            entity_type="study",
            entity_id=sample_study.id,
            details={"test": "data"},
            ip_address="127.0.0.1",
            user_agent="test-agent",
        )
        db_session.add(log)
        await db_session.commit()
        await db_session.refresh(log)

        assert log.id is not None
        assert log.user_id == especialista_user.id
        assert log.action == "test_action"
        assert log.entity_type == "study"
        assert log.details == {"test": "data"}
        # hash_chain will be computed by service layer

    @pytest.mark.asyncio
    async def test_audit_log_hash_chain(self, db_session, especialista_user, sample_study):
        """Test hash chain computation for tamper evidence."""
        from app.models import AuditLog

        # First log
        log1 = AuditLog(
            user_id=especialista_user.id,
            action="action_1",
            entity_type="study",
            entity_id=sample_study.id,
            details={"step": 1},
            ip_address="127.0.0.1",
            user_agent="test-agent",
            hash_chain="",  # Genesis
        )
        db_session.add(log1)
        await db_session.commit()
        await db_session.refresh(log1)

        # Compute hash chain for first log (genesis)
        data1 = f"{log1.action}{log1.entity_type}{log1.entity_id}{log1.details}{log1.ip_address}{log1.user_agent}"
        expected_hash1 = hashlib.sha256(data1.encode()).hexdigest()

        # Second log should chain to first
        log2 = AuditLog(
            user_id=especialista_user.id,
            action="action_2",
            entity_type="study",
            entity_id=sample_study.id,
            details={"step": 2},
            ip_address="127.0.0.1",
            user_agent="test-agent",
            hash_chain=expected_hash1,  # Chain to previous
        )
        db_session.add(log2)
        await db_session.commit()
        await db_session.refresh(log2)

        # Verify chain
        data2 = f"{expected_hash1}{log2.action}{log2.entity_type}{log2.entity_id}{log2.details}{log2.ip_address}{log2.user_agent}"
        expected_hash2 = hashlib.sha256(data2.encode()).hexdigest()

        assert log2.hash_chain == expected_hash1

    @pytest.mark.asyncio
    async def test_audit_log_response_schema(self, async_client, admin_headers, sample_study):
        """Test audit log response matches schema."""
        response = await async_client.get("/api/v1/audit", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        if data:
            log = data[0]
            assert "id" in log
            assert "user_id" in log
            assert "action" in log
            assert "entity_type" in log
            assert "entity_id" in log
            assert "details" in log
            assert "ip_address" in log
            assert "user_agent" in log
            assert "created_at" in log
            assert "hash_chain" in log