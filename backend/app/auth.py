from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID
from fastapi import Depends, HTTPException, status, Header, Query
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import hmac

from app.config import get_settings
from app.database import get_db
from app.models import User, UserRole

settings = get_settings()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_token_from_header_or_query(
    authorization: Optional[str] = Header(None),
    token: Optional[str] = Query(None)
) -> Optional[str]:
    """Get token from Authorization header or query parameter (for SSE)"""
    if authorization and authorization.startswith("Bearer "):
        return authorization[7:]
    if token:
        return token
    return None


async def get_current_user_ws(
    token: Optional[str] = Depends(get_token_from_header_or_query),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get current user from token in header or query param"""
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No se pudo validar las credenciales",
            headers={"WWW-Authenticate": "Bearer"},
        )
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
            audience="radreport",
            issuer="radreport-auth",
        )
        if payload.get("type") != "access":
            raise credentials_exception
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(
            sub=payload.get("sub", ""),
            username=username,
            role=UserRole(payload.get("role", "residente")),
            exp=datetime.fromtimestamp(payload.get("exp", 0))
        )
    except JWTError:
        raise credentials_exception
    result = await db.execute(select(User).where(User.username == token_data.username))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user_ws(current_user: User = Depends(get_current_user_ws)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Usuario inactivo")
    return current_user


class TokenData(BaseModel):
    sub: str
    username: str
    role: UserRole
    exp: datetime


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({
        "exp": expire,
        "aud": "radreport",
        "iss": "radreport-auth",
        "type": "access",
    })
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Create a refresh token with longer expiry."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
    to_encode.update({
        "exp": expire,
        "aud": "radreport",
        "iss": "radreport-auth",
        "type": "refresh",
    })
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, 
            settings.secret_key, 
            algorithms=[settings.algorithm],
            audience="radreport",
            issuer="radreport-auth",
        )
        # Verify token type
        if payload.get("type") != "access":
            raise credentials_exception
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(
            sub=payload.get("sub", ""),
            username=username,
            role=UserRole(payload.get("role", "residente")),
            exp=datetime.fromtimestamp(payload.get("exp", 0))
        )
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.username == token_data.username))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise credentials_exception
    return user


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Usuario inactivo")
    return current_user


def require_role(*allowed_roles: UserRole):
    def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permisos para esta acción"
            )
        return current_user
    return role_checker


require_admin = require_role(UserRole.ADMIN)
require_especialista = require_role(UserRole.ESPECIALISTA, UserRole.ADMIN)
require_residente = require_role(UserRole.RESIDENTE, UserRole.ESPECIALISTA, UserRole.ADMIN)
require_tecnico = require_role(UserRole.TECNICO, UserRole.RESIDENTE, UserRole.ESPECIALISTA, UserRole.ADMIN)


# API Key authentication for HL7 inbound endpoint (PACS/HIS systems)
async def verify_hl7_api_key(api_key: str = Depends(oauth2_scheme)) -> str:
    """Verify HL7 API key for inbound messages from PACS/HIS."""
    settings = get_settings()
    expected_hash = settings.hl7_api_key_hash
    
    if expected_hash:
        # Verify using bcrypt (constant-time via passlib)
        if not pwd_context.verify(api_key, expected_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid HL7 API key",
                headers={"WWW-Authenticate": "Bearer"},
            )
    elif settings.hl7_api_key:
        # Backward compatibility: plain key comparison (NOT constant-time, dev only)
        import warnings
        warnings.warn("Using plain HL7_API_KEY comparison (not constant-time). Set HL7_API_KEY_HASH for production.")
        if not hmac.compare_digest(api_key, settings.hl7_api_key):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid HL7 API key",
                headers={"WWW-Authenticate": "Bearer"},
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="HL7 API key not configured",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return api_key


async def get_sync_system_user(db: AsyncSession) -> User:
    """Get or create the system user for background sync operations."""
    settings = get_settings()
    result = await db.execute(select(User).where(User.username == settings.sync_system_username))
    user = result.scalar_one_or_none()
    if not user:
        # Create system sync user
        user = User(
            username=settings.sync_system_username,
            full_name="System Sync User",
            role=UserRole.TECNICO,
            hashed_password=get_password_hash(""),
            is_active=True,
            email="system@radreport.local",
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    return user


async def verify_refresh_token(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Verify refresh token and return user (for token refresh endpoint)."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
            audience="radreport",
            issuer="radreport-auth",
        )
        if payload.get("type") != "refresh":
            raise credentials_exception
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise credentials_exception
    return user