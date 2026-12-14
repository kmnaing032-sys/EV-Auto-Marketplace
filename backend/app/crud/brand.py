import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.brand import EVBrand
from app.models.car import EVCar


async def get_brand_by_id(db: AsyncSession, brand_id: uuid.UUID) -> EVBrand | None:
    """Fetch an EV brand by UUID."""
    result = await db.execute(select(EVBrand).where(EVBrand.id == brand_id))
    return result.scalar_one_or_none()


async def get_brand_by_name_or_slug(
    db: AsyncSession,
    name: str,
    slug: str,
) -> EVBrand | None:
    """Fetch an EV brand matching either name (case-insensitive) or slug."""
    result = await db.execute(
        select(EVBrand).where(
            (func.lower(EVBrand.name) == name.strip().lower()) | (EVBrand.slug == slug)
        )
    )
    return result.scalar_one_or_none()


async def list_brands(
    db: AsyncSession,
    *,
    active_only: bool = True,
) -> list[EVBrand]:
    """List EV brands ordered alphabetically."""
    stmt = select(EVBrand).order_by(EVBrand.name.asc())
    if active_only:
        stmt = stmt.where(EVBrand.is_active.is_(True))
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def count_brand_vehicles(db: AsyncSession, brand_id: uuid.UUID) -> int:
    """Count EV vehicles associated with a brand."""
    result = await db.execute(
        select(func.count()).select_from(EVCar).where(EVCar.brand_id == brand_id)
    )
    return int(result.scalar_one())
