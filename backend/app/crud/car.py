import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.car import EVCar


async def get_car_by_id(db: AsyncSession, car_id: uuid.UUID) -> EVCar | None:
    """Fetch an EV car by UUID."""
    result = await db.execute(select(EVCar).where(EVCar.id == car_id))
    return result.scalar_one_or_none()


async def get_car_by_slug(db: AsyncSession, slug: str) -> EVCar | None:
    """Fetch an EV car by slug."""
    result = await db.execute(select(EVCar).where(EVCar.slug == slug))
    return result.scalar_one_or_none()
