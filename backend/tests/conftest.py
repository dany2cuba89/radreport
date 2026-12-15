import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy import text
from uuid import uuid4
from datetime import datetime, timedelta

from app.main import app
from app.database import get_db, Base
from app.models import User, UserRole, Patient, Study, StudyStatus, Template, Modality
from app.auth import create_access_token, get_password_hash

# Test database - SQLite in-memory for speed
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session(test_engine):
    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def async_client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


# User factories
@pytest_asyncio.fixture
async def admin_user(db_session):
    user = User(
        username="admin_test",
        email="admin@test.com",
        full_name="Admin Test",
        role=UserRole.ADMIN,
        hashed_password=get_password_hash("admin123"),
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def especialista_user(db_session):
    user = User(
        username="especialista_test",
        email="especialista@test.com",
        full_name="Dr. Especialista",
        role=UserRole.ESPECIALISTA,
        hashed_password=get_password_hash("pass1234"),
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def residente_user(db_session):
    user = User(
        username="residente_test",
        email="residente@test.com",
        full_name="Dr. Residente",
        role=UserRole.RESIDENTE,
        hashed_password=get_password_hash("pass1234"),
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def tecnico_user(db_session):
    user = User(
        username="tecnico_test",
        email="tecnico@test.com",
        full_name="Técnico Test",
        role=UserRole.TECNICO,
        hashed_password=get_password_hash("pass1234"),
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


# Auth headers
@pytest.fixture
def admin_headers(admin_user):
    token = create_access_token(data={"sub": admin_user.username, "user_id": str(admin_user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def especialista_headers(especialista_user):
    token = create_access_token(data={"sub": especialista_user.username, "user_id": str(especialista_user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def residente_headers(residente_user):
    token = create_access_token(data={"sub": residente_user.username, "user_id": str(residente_user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def tecnico_headers(tecnico_user):
    token = create_access_token(data={"sub": tecnico_user.username, "user_id": str(tecnico_user.id)})
    return {"Authorization": f"Bearer {token}"}


# Patient factory
@pytest_asyncio.fixture
async def sample_patient(db_session, especialista_user):
    patient = Patient(
        mrn="MRN-TEST-001",
        ci="12345678",
        first_name="Juan",
        last_name="Pérez",
        birth_date=datetime(1980, 5, 15),
        sex="M",
        phone="555-1234",
        address="Calle Test 123",
    )
    db_session.add(patient)
    await db_session.commit()
    await db_session.refresh(patient)
    return patient


# Template factory
@pytest_asyncio.fixture
async def sample_template(db_session, especialista_user):
    template = Template(
        name="TAC Tórax Estándar",
        modality=Modality.CT,
        body_part="Tórax",
        description="Plantilla estándar para TAC de tórax",
        sections=[
            {"id": "sec-1", "label": "Técnica", "required": True, "default_text": "TAC de tórax con contraste.", "order": 0},
            {"id": "sec-2", "label": "Hallazgos", "required": True, "default_text": "Sin hallazgos patológicos.", "order": 1},
            {"id": "sec-3", "label": "Conclusión", "required": True, "default_text": "Estudio normal.", "order": 2},
        ],
        version="1.0",
        is_active=True,
        created_by=especialista_user.id,
    )
    db_session.add(template)
    await db_session.commit()
    await db_session.refresh(template)
    return template


# Study factory
@pytest_asyncio.fixture
async def sample_study(db_session, sample_patient, especialista_user, sample_template):
    study = Study(
        accession_number="ACC-TEST-001",
        patient_id=sample_patient.id,
        author_id=especialista_user.id,
        study_instance_uid="1.2.3.4.5.6.7.8.9",
        modality=Modality.CT,
        study_description="TAC de tórax",
        body_part="Tórax",
        study_date=datetime.now(),
        study_time="10:00",
        priority=0,
        template_id=sample_template.id,
        status=StudyStatus.BORRADOR,
        report_text="",
        structured_data={},
    )
    db_session.add(study)
    await db_session.commit()
    await db_session.refresh(study)
    return study


# Cleanup fixture
@pytest_asyncio.fixture(autouse=True)
async def cleanup_db(db_session):
    yield
    # Clean up after each test
    await db_session.execute(text("DELETE FROM audit_logs"))
    await db_session.execute(text("DELETE FROM digital_signatures"))
    await db_session.execute(text("DELETE FROM studies"))
    await db_session.execute(text("DELETE FROM templates"))
    await db_session.execute(text("DELETE FROM patients"))
    await db_session.execute(text("DELETE FROM users"))
    await db_session.commit()