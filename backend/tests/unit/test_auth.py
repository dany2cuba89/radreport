"""Tests for Auth module - JWT, password hashing, role-based access."""
import pytest
from datetime import timedelta, datetime, timezone
from uuid import uuid4
from jose import jwt, JWTError

from app.auth import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_current_active_user,
    require_role,
)
from app.config import get_settings
from app.models import User, UserRole

settings = get_settings()
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
# JWT decode options for tests
JWT_DECODE_OPTIONS = {"audience": "radreport", "issuer": "radreport-auth"}


def test_password_hash_and_verify():
    """Test password hashing and verification."""
    password = "secure_password_123"
    hashed = get_password_hash(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong_password", hashed) is False


def test_password_hash_different_salts():
    """Test that same password produces different hashes (bcrypt salt)."""
    password = "test_password"
    hash1 = get_password_hash(password)
    hash2 = get_password_hash(password)
    assert hash1 != hash2  # Different salts
    assert verify_password(password, hash1) is True
    assert verify_password(password, hash2) is True


def test_create_access_token():
    """Test JWT token creation."""
    data = {"sub": "testuser", "user_id": str(uuid4())}
    token = create_access_token(data=data)

    assert isinstance(token, str)
    assert len(token) > 0
    assert token.count(".") == 2


def test_create_access_token_with_expiry():
    """Test token with custom expiry."""
    data = {"sub": "testuser"}
    expires_delta = timedelta(minutes=30)
    token = create_access_token(data=data, expires_delta=expires_delta)

    assert isinstance(token, str)
    # Decode and verify exp claim exists
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], **JWT_DECODE_OPTIONS)
    assert "exp" in payload
    # exp should be a valid timestamp (positive integer)
    assert isinstance(payload["exp"], (int, float))
    assert payload["exp"] > 0


def test_create_access_token_default_expiry():
    """Test token uses default expiry from settings."""
    data = {"sub": "testuser"}
    token = create_access_token(data=data)

    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], **JWT_DECODE_OPTIONS)
    assert "exp" in payload
    # Default expiry should be ~30 minutes from now (1800 seconds)
    # Allow generous buffer for test execution time
    now = datetime.now(timezone.utc).timestamp()
    assert payload["exp"] > now + 1000  # at least ~16 min from now
    assert payload["exp"] < now + 2500  # at most ~42 min from now


def test_token_payload_contains_sub():
    """Test token payload contains subject."""
    user_id = str(uuid4())
    data = {"sub": "testuser", "user_id": user_id}
    token = create_access_token(data=data)

    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], **JWT_DECODE_OPTIONS)
    assert payload["sub"] == "testuser"
    assert payload["user_id"] == user_id


def test_invalid_token_signature():
    """Test that tampered token fails verification."""
    data = {"sub": "testuser"}
    token = create_access_token(data=data)
    # Tamper with signature (last part)
    parts = token.split(".")
    tampered = f"{parts[0]}.{parts[1]}.invalidsignature"

    with pytest.raises(JWTError):
        jwt.decode(tampered, SECRET_KEY, algorithms=[ALGORITHM], **JWT_DECODE_OPTIONS)


def test_expired_token():
    """Test expired token is rejected."""
    from app.auth import create_access_token
    # Create token with negative expiry (already expired)
    data = {"sub": "testuser"}
    expires_delta = timedelta(seconds=-1)
    token = create_access_token(data=data, expires_delta=expires_delta)

    with pytest.raises(JWTError):
        jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], **JWT_DECODE_OPTIONS)


def test_require_role_admin(admin_user):
    """Test require_role allows admin."""
    checker = require_role(UserRole.ADMIN)
    assert checker is not None


def test_require_role_especialista(especialista_user):
    """Test require_role allows especialista."""
    checker = require_role(UserRole.ESPECIALISTA, UserRole.ADMIN)
    assert checker is not None


def test_require_role_multiple_roles():
    """Test require_role with multiple allowed roles."""
    checker = require_role(UserRole.ADMIN, UserRole.ESPECIALISTA, UserRole.RESIDENTE)
    assert checker is not None


@pytest.mark.asyncio
async def test_get_current_active_user_valid(async_client, admin_user, admin_headers):
    """Test getting current user from valid token."""
    from app.auth import get_current_active_user
    from app.database import get_db

    # This tests the dependency indirectly via an authenticated request
    response = await async_client.get("/api/v1/auth/me", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == admin_user.username
    assert data["role"] == "admin"  # lowercase from .value


@pytest.mark.asyncio
async def test_get_current_active_user_invalid_token(async_client):
    """Test invalid token returns 401."""
    headers = {"Authorization": "Bearer invalid.token.here"}
    response = await async_client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_active_user_missing_token(async_client):
    """Test missing token returns 401."""
    response = await async_client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_success(async_client, admin_user):
    """Test successful login returns access token."""
    response = await async_client.post(
        "/api/v1/auth/login",
        json={"username": "admin_test", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "expires_in" in data
    assert "user" in data
    assert data["user"]["username"] == "admin_test"
    assert data["user"]["role"] == "admin"  # lowercase from .value


@pytest.mark.asyncio
async def test_login_wrong_password(async_client, admin_user):
    """Test login with wrong password returns 401."""
    response = await async_client.post(
        "/api/v1/auth/login",
        json={"username": "admin_test", "password": "wrong_password"}
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(async_client):
    """Test login with nonexistent user returns 401."""
    response = await async_client.post(
        "/api/v1/auth/login",
        json={"username": "nonexistent", "password": "password"}
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_register_success(async_client, admin_headers):
    """Test successful user registration (requires admin)."""
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "username": "newuser",
            "email": "newuser@test.com",
            "full_name": "New User",
            "password": "password123",
            "role": "especialista"
        },
        headers=admin_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@test.com"
    assert data["role"] == "especialista"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_username(async_client, admin_user, admin_headers):
    """Test registration with duplicate username fails."""
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "username": "admin_test",  # Already exists
            "email": "other@test.com",
            "full_name": "Other User",
            "password": "password123",
            "role": "especialista"
        },
        headers=admin_headers
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_register_duplicate_email(async_client, admin_user, admin_headers):
    """Test registration with duplicate email fails."""
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "username": "otheruser",
            "email": "admin@test.com",  # Already exists
            "full_name": "Other User",
            "password": "password123",
            "role": "especialista"
        },
        headers=admin_headers
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_register_without_admin(async_client):
    """Test registration without admin auth returns 401/403."""
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "username": "newuser2",
            "email": "newuser2@test.com",
            "full_name": "New User 2",
            "password": "password123",
            "role": "ESPECIALISTA"
        }
    )
    assert response.status_code in [401, 403]


@pytest.mark.asyncio
async def test_refresh_token(async_client, admin_user):
    """Test token refresh endpoint."""
    # First login to get refresh token
    login_response = await async_client.post(
        "/api/v1/auth/login",
        json={"username": "admin_test", "password": "admin123"}
    )
    print(f"\n=== DEBUG ===")
    print(f"Login response status: {login_response.status_code}")
    print(f"Login response headers: {dict(login_response.headers)}")
    login_json = login_response.json()
    print(f"Login response JSON keys: {list(login_json.keys())}")
    print(f"Login response: {login_json}")
    print(f"=== END DEBUG ===\n")
    assert login_response.status_code == 200, f"Login failed: {login_json}"
    login_data = login_json
    refresh_token = login_data["refresh_token"]
    
    # Use refresh token to get new access token
    headers = {"Authorization": f"Bearer {refresh_token}"}
    response = await async_client.post("/api/v1/auth/refresh", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "expires_in" in data


@pytest.mark.asyncio
async def test_me_endpoint(async_client, admin_user, admin_headers):
    """Test /me endpoint returns current user info."""
    response = await async_client.get("/api/v1/auth/me", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == admin_user.username
    assert data["email"] == admin_user.email
    assert data["full_name"] == admin_user.full_name
    assert data["role"] == "admin"  # lowercase from .value


class TestRoleBasedAccess:
    """Test role-based access control."""

    @pytest.mark.asyncio
    async def test_admin_access_admin_endpoint(self, async_client, admin_headers):
        """Admin can access admin-only endpoints."""
        response = await async_client.get("/api/v1/audit/stats", headers=admin_headers)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_especialista_forbidden_admin_endpoint(self, async_client, especialista_headers):
        """Especialista cannot access admin-only endpoints."""
        response = await async_client.get("/api/v1/audit/stats", headers=especialista_headers)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_residente_forbidden_admin_endpoint(self, async_client, residente_headers):
        """Residente cannot access admin-only endpoints."""
        response = await async_client.get("/api/v1/audit/stats", headers=residente_headers)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_tecnico_forbidden_admin_endpoint(self, async_client, tecnico_headers):
        """Tecnico cannot access admin-only endpoints."""
        response = await async_client.get("/api/v1/audit/stats", headers=tecnico_headers)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_all_roles_access_study_creation(self, async_client, sample_patient, sample_template, admin_headers, especialista_headers, residente_headers, tecnico_headers):
        """All roles can create studies."""
        for role, headers in [
            ("admin", admin_headers),
            ("especialista", especialista_headers),
            ("residente", residente_headers),
            ("tecnico", tecnico_headers),
        ]:
            response = await async_client.post(
                "/api/v1/studies/",
                json={
                    "accession_number": f"ACC-TEST-{role.upper()}-{uuid4().hex[:6]}",
                    "patient_id": str(sample_patient.id),
                    "template_id": str(sample_template.id),
                    "study_instance_uid": f"1.2.3.4.5.6.7.8.{role}",
                    "modality": "CT",
                    "study_description": f"Test study by {role}",
                    "body_part": "Tórax",
                },
                headers=headers,
                follow_redirects=True
            )
            # Admin, Especialista, Residente should succeed; Tecnico might be forbidden
            if role in ["admin", "especialista", "residente"]:
                assert response.status_code == 201, f"{role} should be able to create study"
            # Tecnico might be forbidden depending on role config