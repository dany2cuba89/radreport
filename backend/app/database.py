from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy import create_engine

from app.config import get_settings
from app.models import Base

settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    echo=settings.sql_echo,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Sync engine for MWL SCP (runs in separate thread)
sync_database_url = settings.database_url.replace("+aiosqlite", "").replace("postgresql+asyncpg://", "postgresql+psycopg2://")
sync_engine = create_engine(sync_database_url, pool_pre_ping=True, pool_size=5, max_overflow=10)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

SessionLocal = sessionmaker(
    sync_engine,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def get_sync_db():
    """Get synchronous database session for MWL SCP."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _migrate_schema(conn):
    """Migraciones ligeras e idempotentes para bases de datos existentes."""
    from sqlalchemy import inspect, text

    inspector = inspect(conn)
    if "studies" not in inspector.get_table_names():
        return

    columns = {col["name"] for col in inspector.get_columns("studies")}
    if "review_notes" not in columns:
        conn.execute(text("ALTER TABLE studies ADD COLUMN review_notes TEXT"))
    if "author_signed_at" not in columns:
        conn.execute(text("ALTER TABLE studies ADD COLUMN author_signed_at DATETIME"))
    if "assignee_id" not in columns:
        conn.execute(text("ALTER TABLE studies ADD COLUMN assignee_id CHAR(32)"))

    # Flujo anterior -> flujo de 3 estados (recibido / revisado / aprobado)
    conn.execute(text("UPDATE studies SET status = 'recibido' WHERE status IN ('borrador', 'dictado', 'devuelto')"))
    conn.execute(text("UPDATE studies SET status = 'revisado' WHERE status IN ('en_revision')"))
    conn.execute(text("UPDATE studies SET status = 'aprobado' WHERE status IN ('firmado', 'entregado')"))


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(_migrate_schema)


async def close_db():
    await engine.dispose()
    sync_engine.dispose()