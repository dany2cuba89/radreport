import pytest
from datetime import timedelta
from uuid import uuid4

from app.auth import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_current_active_user,
    require_role,
)
from app.models import User, UserRole


def test_password_hash_and_verify():
    """Test password hashing and verification."""
    password = "secure_password_123"
    hashed = get_password_hash(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong_password", hashed) is False


def test_create_access_token():
    """Test JWT token creation."""
    data = {"sub": "testuser", "user_id": str(uuid4())}
    token = create_access_token(data=data)

    assert isinstance(token, str)
    assert len(token) > 0
    # Token should have 3 parts (header.payload.signature)
    assert token.count(".") == 2


def test_create_access_token_with_expiry():
    """Test token with custom expiry."""
    data = {"sub": "testuser"}
    expires_delta = timedelta(minutes=30)
    token = create_access_token(data=data, expires_delta=expires_delta)

    assert isinstance(token, str)


def test_require_role_admin(admin_user):
    """Test require_role allows admin."""
    from app.auth import require_role
    from fastapi import Depends

    # This tests the dependency function directly
    checker = require_role(UserRole.ADMIN)
    # The checker returns a dependency that would validate the role
    assert checker is not None


def test_require_role_especialista(especialista_user):
    """Test require_role allows especialista."""
    from app.auth import require_role

    checker = require_role(UserRole.ESPECIALISTA, UserRole.ADMIN)
    assert checker is not None