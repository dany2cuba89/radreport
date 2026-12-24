from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_active_user, require_role
from app.database import get_db
from app.models import Template, Modality, UserRole
from app.schemas import TemplateCreate, TemplateUpdate, TemplateResponse, TemplateListResponse
from app.services.template_catalog import get_builtin_template, list_builtin_templates

router = APIRouter()


@router.get("", response_model=TemplateListResponse)
async def list_templates(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    modality: Optional[Modality] = Query(None),
    body_part: Optional[str] = Query(None),
    is_active: bool = Query(True),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Combina catálogo oficial versionado con plantillas adicionales guardadas por usuarios."""
    builtin_items = [
        TemplateResponse.model_validate(item)
        for item in list_builtin_templates()
        if item["is_active"] == is_active
        and (modality is None or item["modality"] == modality.value)
        and (body_part is None or body_part.casefold() in (item.get("body_part") or "").casefold())
    ]

    custom_query = select(Template).where(
        Template.is_active == is_active,
        Template.created_by.is_not(None),
    )
    if modality:
        custom_query = custom_query.where(Template.modality == modality)
    if body_part:
        custom_query = custom_query.where(Template.body_part.ilike(f"%{body_part}%"))

    result = await db.execute(custom_query.order_by(Template.created_at.desc()))
    custom_items = [TemplateResponse.model_validate(item) for item in result.scalars().all()]

    all_items = builtin_items + custom_items
    all_items.sort(key=lambda item: (
        item.modality.value if hasattr(item.modality, "value") else str(item.modality),
        item.name.casefold(),
        not item.is_builtin,
    ))
    total = len(all_items)
    page_items = all_items[skip:skip + limit]
    return TemplateListResponse(
        items=page_items,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
    )


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    builtin = get_builtin_template(str(template_id))
    if builtin:
        return TemplateResponse.model_validate(builtin)

    result = await db.execute(select(Template).where(Template.id == template_id))
    template = result.scalar_one_or_none()
    if not template or template.created_by is None:
        raise HTTPException(status_code=404, detail="Plantilla no encontrada")
    return TemplateResponse.model_validate(template)


@router.post("", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    template_data: TemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ESPECIALISTA, UserRole.ADMIN))
):
    template = Template(
        **template_data.model_dump(),
        created_by=current_user.id
    )
    db.add(template)
    await db.commit()
    await db.refresh(template)
    return TemplateResponse.model_validate(template)


@router.patch("/{template_id}", response_model=TemplateResponse)
async def update_template(
    template_id: UUID,
    template_data: TemplateUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ESPECIALISTA, UserRole.ADMIN))
):
    if get_builtin_template(str(template_id)):
        raise HTTPException(status_code=403, detail="Las plantillas oficiales están bloqueadas; duplíquela para personalizarla")

    result = await db.execute(select(Template).where(Template.id == template_id))
    template = result.scalar_one_or_none()
    if not template or template.created_by is None:
        raise HTTPException(status_code=404, detail="Plantilla personalizada no encontrada")

    update_data = template_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)

    await db.commit()
    await db.refresh(template)
    return TemplateResponse.model_validate(template)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(
    template_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN))
):
    if get_builtin_template(str(template_id)):
        raise HTTPException(status_code=403, detail="Las plantillas oficiales no se pueden eliminar")

    result = await db.execute(select(Template).where(Template.id == template_id))
    template = result.scalar_one_or_none()
    if not template or template.created_by is None:
        raise HTTPException(status_code=404, detail="Plantilla personalizada no encontrada")

    template.is_active = False
    await db.commit()

