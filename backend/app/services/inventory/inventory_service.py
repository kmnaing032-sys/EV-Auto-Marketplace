import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.car import CarStatus, EVCar
from app.models.inventory import Inventory


async def sync_car_availability_status(
    db: AsyncSession,
    car_id: uuid.UUID,
) -> CarStatus | None:
    """Keep EVCar.status consistent with Inventory quantities."""
    inv_res = await db.execute(select(Inventory).where(Inventory.car_id == car_id))
    inv = inv_res.scalar_one_or_none()
    car_res = await db.execute(select(EVCar).where(EVCar.id == car_id))
    car = car_res.scalar_one_or_none()
    if not inv or not car or car.status == CarStatus.INACTIVE:
        return car.status if car else None

    available = inv.stock_quantity - inv.reserved_quantity - inv.sold_quantity
    if available > 0:
        car.status = CarStatus.AVAILABLE
    elif inv.reserved_quantity > 0:
        car.status = CarStatus.RESERVED
    else:
        car.status = CarStatus.SOLD
    await db.flush()
    return car.status
