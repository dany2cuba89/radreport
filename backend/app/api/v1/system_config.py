"""
System Configuration API endpoints.
Admin only - for managing XAVIA, IMEDIG, HL7, DICOM, and general settings.
"""
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.auth import get_current_user, require_admin
from app.database import get_db
from app.models import User, SystemConfig
from app.services.license import SystemConfigManager

router = APIRouter(prefix="/system-config", tags=["system-config"])


class ConfigValue(BaseModel):
    value: Any
    type: str
    description: Optional[str] = None
    editable: bool = True
    is_sensitive: bool = False


class ConfigUpdate(BaseModel):
    value: Any


class CategoryConfigResponse(BaseModel):
    category: str
    configs: Dict[str, ConfigValue]


@router.get("", response_model=Dict[str, Dict[str, ConfigValue]])
async def get_all_configs(current_user: User = Depends(require_admin)):
    """Get all system configurations grouped by category (admin only)."""
    return SystemConfigManager.get_all()


@router.get("/category/{category}", response_model=Dict[str, ConfigValue])
async def get_category_configs(
    category: str,
    current_user: User = Depends(require_admin),
):
    """Get configurations for a specific category (admin only)."""
    return SystemConfigManager.get_category(category)


@router.get("/{key}", response_model=ConfigValue)
async def get_config(
    key: str,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific configuration value (admin only)."""
    result = await db.execute(select(SystemConfig).where(SystemConfig.key == key))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail=f"Configuración '{key}' no encontrada")

    value = config.value
    if value is not None:
        if config.value_type == "int":
            value = int(value)
        elif config.value_type == "bool":
            value = value.lower() in ("true", "1", "yes", "on")
        elif config.value_type == "json":
            import json
            value = json.loads(value)

    return ConfigValue(
        value=value,
        type=config.value_type,
        description=config.description,
        editable=config.editable,
        is_sensitive=config.is_sensitive,
    )


@router.put("/{key}", response_model=ConfigValue)
async def update_config(
    key: str,
    data: ConfigUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update a configuration value (admin only)."""
    result = await db.execute(select(SystemConfig).where(SystemConfig.key == key))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail=f"Configuración '{key}' no encontrada")

    if not config.editable:
        raise HTTPException(status_code=403, detail=f"Configuración '{key}' no es editable")

    # Validate type
    try:
        if config.value_type == "int":
            int(data.value)
        elif config.value_type == "bool":
            if str(data.value).lower() not in ("true", "false", "1", "0", "yes", "no", "on", "off"):
                raise ValueError("Invalid boolean")
        elif config.value_type == "json":
            import json
            json.dumps(data.value)
    except (ValueError, TypeError) as e:
        raise HTTPException(status_code=400, detail=f"Valor inválido para tipo {config.value_type}: {e}")

    # Convert value to string for storage
    if config.value_type == "json":
        import json
        str_value = json.dumps(data.value)
    else:
        str_value = str(data.value)

    config.value = str_value
    config.updated_at = datetime.now(timezone.utc)
    config.updated_by = current_user.id
    await db.commit()
    await db.refresh(config)

    return ConfigValue(
        value=data.value,
        type=config.value_type,
        description=config.description,
        editable=config.editable,
        is_sensitive=config.is_sensitive,
    )


# Structured config endpoints for specific services
@router.get("/xavia/config")
async def get_xavia_config(current_user: User = Depends(require_admin)):
    """Get XAVIA configuration (admin only)."""
    return SystemConfigManager.get_xavia_config()


@router.get("/imedig/config")
async def get_imedig_config(current_user: User = Depends(require_admin)):
    """Get IMEDIG configuration (admin only)."""
    return SystemConfigManager.get_imedig_config()


@router.get("/hl7/config")
async def get_hl7_config(current_user: User = Depends(require_admin)):
    """Get HL7 configuration (admin only)."""
    return SystemConfigManager.get_hl7_config()


@router.get("/dicom/storage/config")
async def get_dicom_storage_config(current_user: User = Depends(require_admin)):
    """Get DICOM Storage SCP configuration (admin only)."""
    return SystemConfigManager.get_dicom_storage_config()


@router.get("/dicom/mwl/config")
async def get_dicom_mwl_config(current_user: User = Depends(require_admin)):
    """Get DICOM MWL SCP configuration (admin only)."""
    return SystemConfigManager.get_dicom_mwl_config()


@router.post("/init-defaults")
async def init_default_configs(current_user: User = Depends(require_admin)):
    """Initialize default configuration values (admin only)."""
    SystemConfigManager.init_defaults()
    return {"message": "Configuraciones por defecto inicializadas"}
