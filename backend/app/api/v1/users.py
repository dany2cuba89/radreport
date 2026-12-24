from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_active_user, require_role, get_password_hash, verify_password
from app.config import get_settings
from app.database import get_db
from app.models import User, UserRole
from app.schemas import UserResponse, UserCreate, UserUpdate, AdminUserUpdate

router = APIRouter()


@router.get("/specialists", response_model=List[UserResponse])
async def list_specialists(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get list of active specialists (role=especialista) for study assignment."""
    query = select(User).where(User.role == UserRole.ESPECIALISTA).where(User.is_active == True)
    query = query.order_by(User.full_name)
    result = await db.execute(query)
    specialists = result.scalars().all()
    return [UserResponse.model_validate(u) for u in specialists]


@router.get("", response_model=List[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    role: UserRole = Query(None),
    is_active: bool = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    query = select(User).where(User.username != get_settings().sync_system_username)
    if role:
        query = query.where(User.role == role)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    query = query.offset(skip).limit(limit).order_by(User.created_at.desc())
    result = await db.execute(query)
    users = result.scalars().all()
    return [UserResponse.model_validate(u) for u in users]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or user.username == get_settings().sync_system_username:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return UserResponse.model_validate(user)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    if user_data.username == get_settings().sync_system_username:
        raise HTTPException(status_code=400, detail="Nombre de usuario reservado por el sistema")

    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="El usuario ya existe")

    if user_data.email:
        result = await db.execute(select(User).where(User.email == user_data.email))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="El email ya está registrado")

    user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        role=user_data.role,
        hashed_password=get_password_hash(user_data.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return UserResponse.model_validate(user)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    user_data: AdminUserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Actualiza un usuario.

    - Un administrador puede actualizar cualquier cuenta y cambiar rol/estado.
    - Cada usuario puede actualizar su propio nombre, email y contraseña.
    - Cambiar la propia contraseña exige indicar la contraseña actual.
    """
    is_admin = current_user.role == UserRole.ADMIN
    is_self = current_user.id == user_id
    if not is_admin and not is_self:
        raise HTTPException(status_code=403, detail="No tiene permiso para modificar este usuario")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or user.username == get_settings().sync_system_username:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    update_data = user_data.model_dump(exclude_unset=True)

    if not is_admin:
        forbidden = {"role", "is_active", "username"} & set(update_data.keys())
        if forbidden:
            raise HTTPException(
                status_code=403,
                detail="Solo un administrador puede cambiar el rol o el estado de una cuenta",
            )

    current_password = update_data.pop("current_password", None)
    if "password" in update_data:
        if is_self:
            if not current_password or not verify_password(current_password, user.hashed_password):
                raise HTTPException(status_code=400, detail="La contraseña actual no es correcta")
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

    for field, value in update_data.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)
    return UserResponse.model_validate(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="No puede eliminarse a sí mismo")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or user.username == get_settings().sync_system_username:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    await db.delete(user)
    await db.commit()