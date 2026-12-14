import uuid

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.crud.brand import get_brand_by_id
from app.crud.car import get_car_by_slug
from app.models.car import CarStatus, EVCar
from app.models.inventory import Inventory
from app.schemas.car import CarCreate
from app.services.audit_service import record_audit_log
from app.utils.slug import slugify


async def create_car(
    db: AsyncSession,
    payload: CarCreate,
    *,
    actor_id: uuid.UUID,
) -> EVCar:
    """Create a new EV car and its initial inventory record."""
    brand = await get_brand_by_id(db, payload.brand_id)
    if not brand:
        raise AppException(
            message="Associated EV brand not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="BRAND_NOT_FOUND",
        )

    base_slug = slugify(f"{brand.name} {payload.model_name} {payload.manufacturing_year}")
    slug = base_slug
    if await get_car_by_slug(db, slug):
        slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"

    car = EVCar(
        brand_id=payload.brand_id,
        model_name=payload.model_name.strip(),
        slug=slug,
        description=payload.description,
        manufacturing_year=payload.manufacturing_year,
        price=payload.price,
        battery_capacity=payload.battery_capacity,
        driving_range=payload.driving_range,
        motor_power=payload.motor_power,
        acceleration=payload.acceleration,
        top_speed=payload.top_speed,
        charging_time=payload.charging_time,
        seating_capacity=payload.seating_capacity,
        body_type=payload.body_type,
        transmission=payload.transmission,
        color=payload.color.strip(),
        condition=payload.condition,
        status=CarStatus.AVAILABLE,
        is_featured=payload.is_featured,
    )
    db.add(car)
    await db.flush()

    inventory = Inventory(
        car_id=car.id,
        stock_quantity=payload.stock_quantity,
        reserved_quantity=0,
        sold_quantity=0,
    )
    db.add(inventory)

    await record_audit_log(
        db,
        actor_id=actor_id,
        action="CREATE_CAR",
        entity_type="EVCar",
        entity_id=str(car.id),
        details=f"Created EV car '{brand.name} {car.model_name}' (stock={payload.stock_quantity})",
    )
    await db.commit()
    await db.refresh(car)
    return car


async def get_car_or_404(db: AsyncSession, car_id: uuid.UUID) -> EVCar:
    """Return an EV car by ID or raise 404."""
    from app.crud.car import get_car_by_id

    car = await get_car_by_id(db, car_id)
    if not car:
        raise AppException(
            message="EV car not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CAR_NOT_FOUND",
        )
    return car


async def list_cars_admin(
    db: AsyncSession,
    *,
    limit: int = 20,
    offset: int = 0,
) -> list[EVCar]:
    """List all EV cars for admin management."""
    from sqlalchemy import select

    result = await db.execute(
        select(EVCar).order_by(EVCar.created_at.desc()).limit(limit).offset(offset)
    )
    return list(result.scalars().all())


async def update_car(
    db: AsyncSession,
    car_id: uuid.UUID,
    payload: "CarUpdate",
    *,
    actor_id: uuid.UUID,
) -> EVCar:
    """Update an EV car's details."""
    car = await get_car_or_404(db, car_id)
    update_data = payload.model_dump(exclude_unset=True)

    if "brand_id" in update_data:
        brand = await get_brand_by_id(db, update_data["brand_id"])
        if not brand:
            raise AppException(
                message="Associated EV brand not found.",
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="BRAND_NOT_FOUND",
            )

    for field, value in update_data.items():
        setattr(car, field, value)

    await record_audit_log(
        db,
        actor_id=actor_id,
        action="UPDATE_CAR",
        entity_type="EVCar",
        entity_id=str(car.id),
        details=f"Updated fields: {', '.join(update_data.keys())}",
    )
    await db.commit()
    await db.refresh(car)
    return car


async def archive_car(
    db: AsyncSession,
    car_id: uuid.UUID,
    *,
    actor_id: uuid.UUID,
) -> EVCar:
    """Archive an EV car by setting status to INACTIVE."""
    car = await get_car_or_404(db, car_id)
    car.status = CarStatus.INACTIVE
    await record_audit_log(
        db,
        actor_id=actor_id,
        action="ARCHIVE_CAR",
        entity_type="EVCar",
        entity_id=str(car.id),
        details=f"Archived EV car '{car.model_name}'",
    )
    await db.commit()
    await db.refresh(car)
    return car


async def delete_car(
    db: AsyncSession,
    car_id: uuid.UUID,
    *,
    actor_id: uuid.UUID,
) -> None:
    """Delete an EV car only if no order items reference it."""
    from sqlalchemy import func, select
    from app.models.order import OrderItem

    car = await get_car_or_404(db, car_id)
    order_count = int(
        (
            await db.execute(
                select(func.count()).select_from(OrderItem).where(OrderItem.car_id == car_id)
            )
        ).scalar_one()
    )
    if order_count > 0:
        raise AppException(
            message="Cannot delete vehicle with existing orders. Archive it instead.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="CAR_HAS_ORDERS",
        )

    await record_audit_log(
        db,
        actor_id=actor_id,
        action="DELETE_CAR",
        entity_type="EVCar",
        entity_id=str(car.id),
        details=f"Deleted EV car '{car.model_name}'",
    )
    await db.delete(car)
    await db.commit()
