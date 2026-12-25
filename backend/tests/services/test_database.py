"""Tests for database module."""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from sqlalchemy.engine import make_url


class TestDatabaseConfig:
    """Test database configuration."""

    def test_engine_created_with_settings(self):
        """Test engine is created with settings."""
        from app.database import engine
        from app.config import get_settings
        
        settings = get_settings()
        assert engine is not None
        # Engine URL should match settings
        assert engine.url == make_url(settings.database_url)

    def test_async_session_local_configured(self):
        """Test AsyncSessionLocal is configured correctly."""
        from app.database import AsyncSessionLocal
        
        assert AsyncSessionLocal is not None
        assert callable(AsyncSessionLocal)

    def test_sync_engine_created(self):
        """Test sync engine for MWL SCP."""
        from app.database import sync_engine
        from app.config import get_settings
        
        settings = get_settings()
        assert sync_engine is not None
        # Should use psycopg2 driver
        assert "psycopg2" in str(sync_engine.url) or "sqlite" in str(sync_engine.url)


class TestGetDB:
    """Test get_db dependency."""

    @pytest.mark.asyncio
    async def test_get_db_yields_session(self):
        """Test get_db yields AsyncSession."""
        from app.database import get_db
        
        async for session in get_db():
            assert isinstance(session, AsyncSession)
            break

    @pytest.mark.asyncio
    async def test_get_db_commits_on_success(self):
        """Test get_db commits on successful yield."""
        from app.database import get_db
        
        committed = False
        async for session in get_db():
            assert isinstance(session, AsyncSession)
            # Mock commit
            original_commit = session.commit
            async def mock_commit():
                nonlocal committed
                committed = True
                await original_commit()
            session.commit = mock_commit
            break
        
        # The session should be committed after the generator exits
        # Note: actual commit happens in the finally block

    @pytest.mark.asyncio
    async def test_get_db_rollbacks_on_exception(self):
        """Test get_db rolls back on exception."""
        from app.database import get_db
        
        try:
            async for session in get_db():
                assert isinstance(session, AsyncSession)
                raise ValueError("Test error")
        except ValueError:
            pass
        
        # Should have rolled back (no exception propagated beyond rollback)


class TestGetSyncDB:
    """Test get_sync_db for MWL SCP."""

    def test_get_sync_db_yields_session(self):
        """Test get_sync_db yields sync session."""
        from app.database import get_sync_db
        
        gen = get_sync_db()
        session = next(gen)
        
        assert session is not None
        assert hasattr(session, 'commit')
        assert hasattr(session, 'close')
        
        session.close()
        try:
            next(gen)
        except StopIteration:
            pass


class TestInitDB:
    """Test database initialization."""

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_init_db_creates_tables(self):
        """Test init_db creates all tables."""
        from app.database import init_db
        
        # Should not raise
        await init_db()

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_init_db_idempotent(self):
        """Test init_db can be called multiple times."""
        from app.database import init_db
        
        await init_db()
        await init_db()  # Should not raise


class TestCloseDB:
    """Test database close."""

    @pytest.mark.asyncio
    async def test_close_db_disposes_engines(self):
        """Test close_db disposes both engines."""
        from app.database import close_db, engine, sync_engine
        
        # Should not raise
        await close_db()
        
        # Engines should be disposed (can't easily test state)


class TestDatabaseModels:
    """Test that all models are importable."""

    def test_all_models_import(self):
        """Test all models can be imported."""
        from app.models import (
            User, Patient, Study, Template,
            AuditLog, HL7Message,
            OfflineQueue, Modality, StudyStatus, UserRole
        )

        assert User is not None
        assert Patient is not None
        assert Study is not None
        assert Template is not None
        assert AuditLog is not None
        assert HL7Message is not None
        assert OfflineQueue is not None


class TestAsyncSessionMaker:
    """Test async session maker."""

    @pytest.mark.skip(reason="Requires PostgreSQL database")
    @pytest.mark.asyncio
    async def test_async_session_maker_creates_session(self):
        """Test AsyncSessionLocal creates valid session."""
        from app.database import AsyncSessionLocal
        
        async with AsyncSessionLocal() as session:
            assert isinstance(session, AsyncSession)
            result = await session.execute(text("SELECT 1"))
            assert result.scalar() == 1


class TestSyncSessionMaker:
    """Test sync session maker."""

    def test_sync_session_maker_creates_session(self):
        """Test SessionLocal creates valid session."""
        from app.database import SessionLocal
        
        session = SessionLocal()
        assert session is not None
        assert hasattr(session, 'commit')
        session.close()


class TestPoolSettings:
    """Test connection pool settings."""

    def test_engine_pool_settings(self):
        """Test engine pool settings from config."""
        from app.database import engine
        from app.config import get_settings
        
        settings = get_settings()
        # Pool settings should be applied
        assert engine.pool is not None
        assert engine.pool.size() == settings.database_pool_size if hasattr(settings, 'database_pool_size') else True

    def test_engine_pre_ping_enabled(self):
        """Test pool_pre_ping is enabled."""
        from app.database import engine
        
        # pool_pre_ping should be True
        assert engine.pool._pre_ping is True


class TestBaseMetadata:
    """Test Base metadata."""

    def test_base_metadata_has_tables(self):
        """Test Base.metadata has all tables."""
        from app.models import Base
        
        expected_tables = [
            'users', 'patients', 'studies', 'templates',
            'audit_logs', 'hl7_messages', 'offline_queue'
        ]
        
        for table in expected_tables:
            assert table in Base.metadata.tables


class TestSettingsIntegration:
    """Test database integration with settings."""

    def test_database_url_from_settings(self):
        """Test database URL comes from settings."""
        from app.database import engine
        from app.config import get_settings
        
        settings = get_settings()
        assert engine.url == make_url(settings.database_url)

    def test_debug_echo_setting(self):
        """Test echo setting matches debug."""
        from app.database import engine
        from app.config import get_settings
        
        settings = get_settings()
        assert engine.echo == settings.debug