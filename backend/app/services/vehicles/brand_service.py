import uuid

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.crud.brand import (
    count_brand_vehicles,
    get_brand_by_id,
    get_brand_by_name_or_slug,
    list_brands,
)
from app.models.brand import EVBrand
from app.schemas.brand import BrandCreate, BrandUpdate
from app.services.audit_service import record_audit_log
from app.utils.slug import slugify


async def create_brand(
    db: AsyncSession,
    payload: BrandCreate,
    *,
    actor_id: uuid.UUID,
) -> EVBrand:
    """Create a new EV brand after checking name/slug uniqueness."""
    slug = slugify(payload.name)
    if await get_brand_by_name_or_slug(db, payload.name, slug):
        raise AppException(
            message="An EV brand with this name already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="BRAND_ALREADY_EXISTS",
        )

    brand = EVBrand(
        name=payload.name.strip(),
        slug=slug,
        description=payload.description,
        logo_url=payload.logo_url,
        is_active=payload.is_active,
    )
    db.add(brand)
    await db.flush()
    await record_audit_log(
        db,
        actor_id=actor_id,
        action="CREATE_BRAND",
        entity_type="EVBrand",
        entity_id=str(brand.id),
        details=f"Created brand '{brand.name}'",
    )
    await db.commit()
    await db.refresh(brand)
    return brand


async def get_brand_or_404(db: AsyncSession, brand_id: uuid.UUID) -> EVBrand:
    """Return an EV brand or raise 404."""
    brand = await get_brand_by_id(db, brand_id)
    if not brand:
        raise AppException(
            message="EV brand not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="BRAND_NOT_FOUND",
        )
    return brand


async def get_all_brands(db: AsyncSession, *, active_only: bool = True) -> list[EVBrand]:
    """Return EV brands."""
    return await list_brands(db, active_only=active_only)


async def update_brand(
    db: AsyncSession,
    brand_id: uuid.UUID,
    payload: BrandUpdate,
    *,
    actor_id: uuid.UUID,
) -> EVBrand:
    """Update an EV brand."""
    brand = await get_brand_or_404(db, brand_id)

    if payload.name is not None and payload.name.strip().lower() != brand.name.lower():
        new_slug = slugify(payload.name)
        existing = await get_brand_by_name_or_slug(db, payload.name, new_slug)
        if existing and existing.id != brand.id:
            raise AppException(
                message="An EV brand with this name already exists.",
                status_code=status.HTTP_409_CONFLICT,
                error_code="BRAND_ALREADY_EXISTS",
            )
        brand.name = payload.name.strip()
        brand.slug = new_slug

    if payload.description is not None:
        brand.description = payload.description
    if payload.logo_url is not None:
        brand.logo_url = payload.logo_url
    if payload.is_active is not None:
        brand.is_active = payload.is_active

    await record_audit_log(
        db,
        actor_id=actor_id,
        action="UPDATE_BRAND",
        entity_type="EVBrand",
        entity_id=str(brand.id),
        details=f"Updated brand '{brand.name}'",
    )
    await db.commit()
    await db.refresh(brand)
    return brand


async def delete_brand(
    db: AsyncSession,
    brand_id: uuid.UUID,
    *,
    actor_id: uuid.UUID,
) -> None:
    """Delete an EV brand if no dependent vehicles exist."""
    brand = await get_brand_or_404(db, brand_id)
    vehicle_count = await count_brand_vehicles(db, brand_id)
    if vehicle_count > 0:
        raise AppException(
            message="Cannot delete brand with existing vehicles. Deactivate it instead.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="BRAND_HAS_VEHICLES",
        )

    await record_audit_log(
        db,
        actor_id=actor_id,
        action="DELETE_BRAND",
        entity_type="EVBrand",
        entity_id=str(brand.id),
        details=f"Deleted brand '{brand.name}'",
    )
    await db.delete(brand)
    await db.commit()
