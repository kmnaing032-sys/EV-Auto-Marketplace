import csv
import io
import uuid
from decimal import Decimal

from fastapi import status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.models.audit_log import AuditLog
from app.models.car import CarStatus, EVCar
from app.models.inventory import Inventory
from app.models.order import Order, OrderStatus
from app.models.payment import Payment, PaymentStatus
from app.models.user import User, UserRole
from app.schemas.admin import DashboardSummaryResponse
from app.services.audit_service import record_audit_log
from app.services.inventory.inventory_service import sync_car_availability_status


async def get_dashboard_summary(db: AsyncSession) -> DashboardSummaryResponse:
    """Compute real-time admin dashboard metrics."""
    total_users = int((await db.execute(select(func.count()).select_from(User))).scalar_one())
    total_vehicles = int((await db.execute(select(func.count()).select_from(EVCar))).scalar_one())
    available_vehicles = int(
        (
            await db.execute(
                select(func.count()).select_from(EVCar).where(EVCar.status == CarStatus.AVAILABLE)
            )
        ).scalar_one()
    )
    reserved_vehicles = int(
        (
            await db.execute(
                select(func.count()).select_from(EVCar).where(EVCar.status == CarStatus.RESERVED)
            )
        ).scalar_one()
    )
    sold_vehicles = int(
        (
            await db.execute(
                select(func.count()).select_from(EVCar).where(EVCar.status == CarStatus.SOLD)
            )
        ).scalar_one()
    )
    total_orders = int((await db.execute(select(func.count()).select_from(Order))).scalar_one())
    pending_orders = int(
        (
            await db.execute(
                select(func.count())
                .select_from(Order)
                .where(
                    Order.status.in_(
                        [OrderStatus.PENDING, OrderStatus.RESERVED, OrderStatus.AWAITING_PAYMENT]
                    )
                )
            )
        ).scalar_one()
    )
    successful_payments = int(
        (
            await db.execute(
                select(func.count())
                .select_from(Payment)
                .where(Payment.payment_status == PaymentStatus.SUCCEEDED)
            )
        ).scalar_one()
    )
    revenue_raw = (
        await db.execute(
            select(func.coalesce(func.sum(Payment.amount), 0)).where(
                Payment.payment_status == PaymentStatus.SUCCEEDED
            )
        )
    ).scalar_one()

    return DashboardSummaryResponse(
        total_users=total_users,
        total_vehicles=total_vehicles,
        available_vehicles=available_vehicles,
        reserved_vehicles=reserved_vehicles,
        sold_vehicles=sold_vehicles,
        total_orders=total_orders,
        pending_orders=pending_orders,
        successful_payments=successful_payments,
        total_revenue=Decimal(str(revenue_raw)),
    )


async def list_customers_admin(
    db: AsyncSession,
    *,
    q: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[User]:
    stmt = (
        select(User)
        .where(User.role == UserRole.CUSTOMER)
        .order_by(User.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(User.full_name.ilike(pattern), User.email.ilike(pattern))
        )
    res = await db.execute(stmt)
    return list(res.scalars().all())


async def set_user_active_status(
    db: AsyncSession,
    *,
    target_user_id: uuid.UUID,
    is_active: bool,
    actor_id: uuid.UUID,
) -> User:
    res = await db.execute(select(User).where(User.id == target_user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise AppException(
            message="User not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="USER_NOT_FOUND",
        )
    user.is_active = is_active
    await record_audit_log(
        db,
        actor_id=actor_id,
        action="SET_USER_ACTIVE_STATUS",
        entity_type="User",
        entity_id=str(user.id),
        details=f"is_active={is_active}",
    )
    await db.commit()
    await db.refresh(user)
    return user


async def list_inventories_admin(db: AsyncSession) -> list[Inventory]:
    res = await db.execute(select(Inventory).order_by(Inventory.updated_at.desc()))
    return list(res.scalars().all())


async def update_inventory_stock(
    db: AsyncSession,
    *,
    car_id: uuid.UUID,
    stock_quantity: int,
    actor_id: uuid.UUID,
) -> Inventory:
    res = await db.execute(select(Inventory).where(Inventory.car_id == car_id))
    inv = res.scalar_one_or_none()
    if not inv:
        raise AppException(
            message="Inventory record not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="INVENTORY_NOT_FOUND",
        )
    min_required = inv.reserved_quantity + inv.sold_quantity
    if stock_quantity < min_required:
        raise AppException(
            message=f"Stock quantity cannot be less than reserved + sold ({min_required}).",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_STOCK_QUANTITY",
        )
    inv.stock_quantity = stock_quantity
    await sync_car_availability_status(db, car_id)
    await record_audit_log(
        db,
        actor_id=actor_id,
        action="UPDATE_INVENTORY",
        entity_type="Inventory",
        entity_id=str(car_id),
        details=f"stock_quantity={stock_quantity}",
    )
    await db.commit()
    await db.refresh(inv)
    return inv


async def generate_sales_csv(db: AsyncSession) -> str:
    """Generate CSV export of all orders."""
    res = await db.execute(select(Order).order_by(Order.created_at.desc()))
    orders = list(res.scalars().all())

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["order_number", "user_id", "status", "total_amount", "currency", "created_at"]
    )
    for o in orders:
        writer.writerow(
            [
                o.order_number,
                str(o.user_id),
                o.status.value,
                str(o.total_amount),
                o.currency,
                o.created_at.isoformat(),
            ]
        )
    return buf.getvalue()


async def list_audit_logs_admin(
    db: AsyncSession,
    *,
    limit: int = 100,
    offset: int = 0,
) -> list[AuditLog]:
    res = await db.execute(
        select(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(res.scalars().all())
