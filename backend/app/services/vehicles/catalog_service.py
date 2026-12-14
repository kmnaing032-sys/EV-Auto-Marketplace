import uuid
from decimal import Decimal
from typing import Literal

from fastapi import status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.models.brand import EVBrand
from app.models.car import CarBodyType, CarStatus, EVCar


async def query_public_catalog(
    db: AsyncSession,
    *,
    q: str | None = None,
    brand_id: uuid.UUID | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    manufacturing_year: int | None = None,
    min_range: int | None = None,
    min_battery: Decimal | None = None,
    body_type: CarBodyType | None = None,
    availability: CarStatus | None = None,
    sort_by: Literal["newest", "price_asc", "price_desc", "range_desc"] = "newest",
    page: int = 1,
    page_size: int = 12,
) -> tuple[list[EVCar], int]:
    """Query public EV catalog with search, filters, sorting, and pagination."""
    stmt = (
        select(EVCar)
        .join(EVBrand, EVCar.brand_id == EVBrand.id)
        .where(EVBrand.is_active.is_(True))
    )

    if availability is not None:
        if availability == CarStatus.INACTIVE:
            return [], 0
        stmt = stmt.where(EVCar.status == availability)
    else:
        stmt = stmt.where(EVCar.status != CarStatus.INACTIVE)

    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                EVCar.model_name.ilike(pattern),
                EVBrand.name.ilike(pattern),
                EVCar.description.ilike(pattern),
            )
        )

    if brand_id is not None:
        stmt = stmt.where(EVCar.brand_id == brand_id)
    if min_price is not None:
        stmt = stmt.where(EVCar.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(EVCar.price <= max_price)
    if manufacturing_year is not None:
        stmt = stmt.where(EVCar.manufacturing_year == manufacturing_year)
    if min_range is not None:
        stmt = stmt.where(EVCar.driving_range >= min_range)
    if min_battery is not None:
        stmt = stmt.where(EVCar.battery_capacity >= min_battery)
    if body_type is not None:
        stmt = stmt.where(EVCar.body_type == body_type)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = int((await db.execute(count_stmt)).scalar_one())

    if sort_by == "price_asc":
        stmt = stmt.order_by(EVCar.price.asc())
    elif sort_by == "price_desc":
        stmt = stmt.order_by(EVCar.price.desc())
    elif sort_by == "range_desc":
        stmt = stmt.order_by(EVCar.driving_range.desc())
    else:
        stmt = stmt.order_by(EVCar.created_at.desc())

    offset = (page - 1) * page_size
    stmt = stmt.limit(page_size).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all()), total


async def get_featured_cars(db: AsyncSession, limit: int = 8) -> list[EVCar]:
    """Return featured available EV cars."""
    result = await db.execute(
        select(EVCar)
        .join(EVBrand, EVCar.brand_id == EVBrand.id)
        .where(
            EVBrand.is_active.is_(True),
            EVCar.is_featured.is_(True),
            EVCar.status == CarStatus.AVAILABLE,
        )
        .order_by(EVCar.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_latest_cars(db: AsyncSession, limit: int = 8) -> list[EVCar]:
    """Return latest available EV cars."""
    result = await db.execute(
        select(EVCar)
        .join(EVBrand, EVCar.brand_id == EVBrand.id)
        .where(
            EVBrand.is_active.is_(True),
            EVCar.status == CarStatus.AVAILABLE,
        )
        .order_by(EVCar.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_public_car_detail(
    db: AsyncSession,
    car_id_or_slug: str,
) -> EVCar:
    """Retrieve a public EV car by UUID or slug (excluding INACTIVE)."""
    stmt = select(EVCar).join(EVBrand, EVCar.brand_id == EVBrand.id).where(
        EVBrand.is_active.is_(True),
        EVCar.status != CarStatus.INACTIVE,
    )
    try:
        car_uuid = uuid.UUID(car_id_or_slug)
        stmt = stmt.where(EVCar.id == car_uuid)
    except ValueError:
        stmt = stmt.where(EVCar.slug == car_id_or_slug)

    result = await db.execute(stmt)
    car = result.scalar_one_or_none()
    if not car:
        raise AppException(
            message="EV car not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CAR_NOT_FOUND",
        )
    return car
