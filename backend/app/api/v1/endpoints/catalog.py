import uuid
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Query, status

from app.database.dependencies import DbSession
from app.models.car import CarBodyType, CarStatus
from app.schemas.car import CarResponse
from app.schemas.catalog import PaginatedResponse
from app.services.vehicles.catalog_service import (
    get_featured_cars,
    get_latest_cars,
    get_public_car_detail,
    query_public_catalog,
)

router = APIRouter(prefix="/catalog", tags=["Public EV Catalog"])


@router.get(
    "/cars",
    response_model=PaginatedResponse[CarResponse],
    status_code=status.HTTP_200_OK,
    summary="Browse public EV catalog with search, filters, sorting, and pagination",
)
async def browse_catalog(
    db: DbSession,
    q: str | None = Query(default=None, max_length=100),
    brand_id: uuid.UUID | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    manufacturing_year: int | None = Query(default=None, ge=2005),
    min_range: int | None = Query(default=None, ge=0),
    min_battery: Decimal | None = Query(default=None, ge=0),
    body_type: CarBodyType | None = None,
    availability: CarStatus | None = None,
    sort_by: Literal["newest", "price_asc", "price_desc", "range_desc"] = "newest",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
) -> PaginatedResponse[CarResponse]:
    """Browse EV vehicles without authentication."""
    cars, total = await query_public_catalog(
        db,
        q=q,
        brand_id=brand_id,
        min_price=min_price,
        max_price=max_price,
        manufacturing_year=manufacturing_year,
        min_range=min_range,
        min_battery=min_battery,
        body_type=body_type,
        availability=availability,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(
        items=[CarResponse.model_validate(c) for c in cars],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/cars/featured",
    response_model=list[CarResponse],
    status_code=status.HTTP_200_OK,
    summary="List featured EV vehicles",
)
async def list_featured_cars(
    db: DbSession,
    limit: int = Query(default=8, ge=1, le=20),
) -> list[CarResponse]:
    """Return featured available EV vehicles (public)."""
    cars = await get_featured_cars(db, limit=limit)
    return [CarResponse.model_validate(c) for c in cars]


@router.get(
    "/cars/latest",
    response_model=list[CarResponse],
    status_code=status.HTTP_200_OK,
    summary="List latest EV vehicles",
)
async def list_latest_cars(
    db: DbSession,
    limit: int = Query(default=8, ge=1, le=20),
) -> list[CarResponse]:
    """Return latest available EV vehicles (public)."""
    cars = await get_latest_cars(db, limit=limit)
    return [CarResponse.model_validate(c) for c in cars]


@router.get(
    "/cars/{car_id_or_slug}",
    response_model=CarResponse,
    status_code=status.HTTP_200_OK,
    summary="Get public EV vehicle details by ID or slug",
)
async def get_catalog_car_detail(
    car_id_or_slug: str,
    db: DbSession,
) -> CarResponse:
    """Retrieve public EV vehicle details by UUID or slug."""
    car = await get_public_car_detail(db, car_id_or_slug)
    return CarResponse.model_validate(car)
