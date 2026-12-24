import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy import text
from uuid import uuid4
from datetime import datetime, timedelta
import factory
from factory.alchemy import SQLAlchemyModelFactory
import os

# Set test environment variables before importing app
os.environ["HL7_API_KEY"] = "test-hl7-api-key"
os.environ["DEBUG"] = "true"
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only-32chars"
os.environ["SYNC_SYSTEM_USERNAME"] = "test-system-sync"
os.environ["LICENSE_PRIVATE_KEY"] = "test"
os.environ["LICENSE_PUBLIC_KEY"] = "test"
# Generate a valid bcrypt hash for testing: bcrypt.hashpw(b"test-hl7-api-key", bcrypt.gensalt())
# $2b$12$bWfn8xjK9YsVFvmhtP8AKOrUbARtZuXo9.NzvKqIotmG3Z3DZm5Qq  (for "test-hl7-api-key")
os.environ["HL7_API_KEY_HASH"] = "$2b$12$bWfn8xjK9YsVFvmhtP8AKOrUbARtZuXo9.NzvKqIotmG3Z3DZm5Qq"
os.environ["CORS_ALLOWED_ORIGINS"] = '["*"]'
os.environ["SQL_ECHO"] = "true"

from app.main import app
from app.database import get_db, Base
from app.models import User, UserRole, Patient, Study, StudyStatus, Template, Modality, AuditLog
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


# Factory Boy factories
class UserFactory(SQLAlchemyModelFactory):
    class Meta:
        model = User
        sqlalchemy_session_persistence = "flush"

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.Sequence(lambda n: f"user{n}@test.com")
    full_name = factory.Sequence(lambda n: f"User {n}")
    role = UserRole.ESPECIALISTA
    hashed_password = get_password_hash("pass1234")
    is_active = True


class PatientFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Patient
        sqlalchemy_session_persistence = "flush"

    mrn = factory.Sequence(lambda n: f"MRN-{n:06d}")
    ci = factory.Sequence(lambda n: f"{10000000 + n}")
    first_name = factory.Faker("first_name", locale="es_ES")
    last_name = factory.Faker("last_name", locale="es_ES")
    birth_date = factory.Faker("date_of_birth", minimum_age=18, maximum_age=90)
    sex = factory.Iterator(["M", "F"])
    phone = factory.Faker("phone_number")
    address = factory.Faker("address")


class TemplateFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Template
        sqlalchemy_session_persistence = "flush"

    name = factory.Sequence(lambda n: f"Template {n}")
    modality = factory.Iterator([Modality.CT, Modality.MR, Modality.DX, Modality.US])
    body_part = factory.Iterator(["Tórax", "Abdomen", "Cráneo", "Columna"])
    description = factory.Faker("sentence")
    sections = factory.LazyAttribute(lambda _: [
        {"id": "sec-1", "label": "Técnica", "required": True, "default_text": "", "order": 0},
        {"id": "sec-2", "label": "Hallazgos", "required": True, "default_text": "", "order": 1},
        {"id": "sec-3", "label": "Conclusión", "required": True, "default_text": "", "order": 2},
    ])
    version = "1.0"
    is_active = True
    created_by = None


class StudyFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Study
        sqlalchemy_session_persistence = "flush"

    accession_number = factory.Sequence(lambda n: f"ACC-{n:06d}")
    patient_id = None
    author_id = None
    study_instance_uid = factory.Sequence(lambda n: f"1.2.3.4.5.6.7.8.{n}")
    modality = factory.Iterator([Modality.CT, Modality.MR, Modality.DX, Modality.US])
    study_description = factory.Faker("sentence")
    body_part = factory.Iterator(["Tórax", "Abdomen", "Cráneo", "Columna"])
    study_date = factory.LazyFunction(datetime.now)
    study_time = factory.Faker("time")
    priority = factory.Faker("random_int", min=0, max=3)
    template_id = None
    status = StudyStatus.RECIBIDO
    report_text = ""
    structured_data = factory.Dict({})


class AuditLogFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AuditLog
        sqlalchemy_session_persistence = "flush"

    user_id = None
    action = factory.Faker("word")
    entity_type = factory.Iterator(["study", "patient", "template", "user"])
    entity_id = factory.Sequence(lambda n: n)
    details = factory.Dict({})
    ip_address = factory.Faker("ipv4")
    user_agent = factory.Faker("user_agent")
    hash_chain = ""


# Fixtures using factories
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


@pytest_asyncio.fixture
async def random_user(db_session):
    """Random user for testing isolation"""
    user = UserFactory()
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def random_patient(db_session):
    patient = PatientFactory()
    db_session.add(patient)
    await db_session.commit()
    await db_session.refresh(patient)
    return patient


@pytest_asyncio.fixture
async def random_template(db_session, especialista_user):
    template = TemplateFactory(created_by=especialista_user.id)
    db_session.add(template)
    await db_session.commit()
    await db_session.refresh(template)
    return template


@pytest_asyncio.fixture
async def random_study(db_session, random_patient, especialista_user, random_template):
    study = StudyFactory(
        patient_id=random_patient.id,
        author_id=especialista_user.id,
        template_id=random_template.id,
    )
    db_session.add(study)
    await db_session.commit()
    await db_session.refresh(study)
    return study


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


# Sample data fixtures (legacy compatibility)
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
        status=StudyStatus.RECIBIDO,
        report_text="",
        structured_data={},
    )
    db_session.add(study)
    await db_session.commit()
    await db_session.refresh(study)
    return study


# Signed study fixture
@pytest_asyncio.fixture
async def signed_study(db_session, sample_study, especialista_user):
    # Update study to APROBADO
    sample_study.status = StudyStatus.APROBADO
    sample_study.report_text = "Informe aprobado de prueba"
    sample_study.author_signed_at = datetime.now()
    sample_study.reviewer_id = especialista_user.id
    sample_study.reviewer_signed_at = datetime.now()
    db_session.add(sample_study)
    await db_session.commit()
    await db_session.refresh(sample_study)
    return sample_study


# Delivered study fixture
@pytest_asyncio.fixture
async def delivered_study(db_session, signed_study, especialista_user):
    # Legado: "entregado" ahora es un metadato de un estudio APROBADO
    signed_study.delivered_at = datetime.now()
    await db_session.commit()
    await db_session.refresh(signed_study)
    return signed_study


# Cleanup fixture
@pytest_asyncio.fixture(autouse=True)
async def cleanup_db(db_session):
    yield
    # Clean up after each test
    await db_session.execute(text("DELETE FROM audit_logs"))
    await db_session.execute(text("DELETE FROM studies"))
    await db_session.execute(text("DELETE FROM templates"))
    await db_session.execute(text("DELETE FROM patients"))
    await db_session.execute(text("DELETE FROM users"))
    await db_session.commit()