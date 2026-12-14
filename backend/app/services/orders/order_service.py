import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppException
from app.models.car import CarStatus, EVCar
from app.models.cart import Cart, CartItem
from app.models.inventory import Inventory
from app.models.order import Order, OrderItem, OrderStatus, OrderStatusHistory
from app.schemas.order import CheckoutRequest
from app.services.audit_service import record_audit_log
from app.services.inventory.inventory_service import sync_car_availability_status

RESERVATION_WINDOW_MINUTES = 30

VALID_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.RESERVED, OrderStatus.CANCELLED},
    OrderStatus.RESERVED: {
        OrderStatus.AWAITING_PAYMENT,
        OrderStatus.PAID,
        OrderStatus.CANCELLED,
        OrderStatus.EXPIRED,
    },
    OrderStatus.AWAITING_PAYMENT: {
        OrderStatus.PAID,
        OrderStatus.CANCELLED,
        OrderStatus.EXPIRED,
    },
    OrderStatus.PAID: {
        OrderStatus.PROCESSING,
        OrderStatus.CONFIRMED,
        OrderStatus.REFUNDED,
    },
    OrderStatus.PROCESSING: {
        OrderStatus.CONFIRMED,
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.CONFIRMED: {OrderStatus.COMPLETED, OrderStatus.CANCELLED},
    OrderStatus.COMPLETED: {OrderStatus.REFUNDED},
    OrderStatus.CANCELLED: set(),
    OrderStatus.REFUNDED: set(),
    OrderStatus.EXPIRED: set(),
}

CANCELLABLE_BY_CUSTOMER = {
    OrderStatus.PENDING,
    OrderStatus.RESERVED,
    OrderStatus.AWAITING_PAYMENT,
}


def _generate_order_number() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"EV-{stamp}-{uuid.uuid4().hex[:8].upper()}"


async def _load_order(db: AsyncSession, order_id: uuid.UUID) -> Order | None:
    result = await db.execute(
        select(Order)
        .options(
            selectinload(Order.items),
            selectinload(Order.status_history),
        )
        .where(Order.id == order_id)
        .execution_options(populate_existing=True)
    )
    return result.scalar_one_or_none()


async def checkout_cart(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: CheckoutRequest,
) -> Order:
    """Create an order from the customer's cart with atomic inventory reservation."""
    cart_res = await db.execute(
        select(Cart)
        .options(selectinload(Cart.items).selectinload(CartItem.car).selectinload(EVCar.brand))
        .where(Cart.user_id == user_id)
    )
    cart = cart_res.scalar_one_or_none()
    if not cart or not cart.items:
        raise AppException(
            message="Your shopping cart is empty.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="EMPTY_CART",
        )

    total_amount = Decimal("0.00")
    order_items_to_create: list[OrderItem] = []

    for cart_item in cart.items:
        car_res = await db.execute(
            select(EVCar)
            .options(selectinload(EVCar.brand))
            .where(EVCar.id == cart_item.car_id)
            .with_for_update()
        )
        car = car_res.scalar_one_or_none()
        if not car or car.status != CarStatus.AVAILABLE:
            raise AppException(
                message="One or more vehicles in your cart are no longer available.",
                status_code=status.HTTP_409_CONFLICT,
                error_code="CAR_UNAVAILABLE",
            )

        inv_res = await db.execute(
            select(Inventory)
            .where(Inventory.car_id == car.id)
            .with_for_update()
        )
        inv = inv_res.scalar_one_or_none()
        available = (
            (inv.stock_quantity - inv.reserved_quantity - inv.sold_quantity)
            if inv
            else 0
        )
        if available < cart_item.quantity:
            raise AppException(
                message=f"Insufficient inventory for {car.model_name}.",
                status_code=status.HTTP_409_CONFLICT,
                error_code="INSUFFICIENT_INVENTORY",
            )

        inv.reserved_quantity += cart_item.quantity
        await sync_car_availability_status(db, car.id)

        unit_price = car.price
        subtotal = unit_price * cart_item.quantity
        total_amount += subtotal

        order_items_to_create.append(
            OrderItem(
                car_id=car.id,
                brand_name=car.brand.name if car.brand else "EV",
                model_name=car.model_name,
                manufacturing_year=car.manufacturing_year,
                color=car.color,
                unit_price=unit_price,
                quantity=cart_item.quantity,
                subtotal=subtotal,
            )
        )

    order = Order(
        order_number=_generate_order_number(),
        user_id=user_id,
        status=OrderStatus.RESERVED,
        total_amount=total_amount,
        currency="USD",
        shipping_address=payload.shipping_address.strip(),
        contact_phone=payload.contact_phone.strip(),
        notes=payload.notes,
        reservation_expires_at=datetime.now(timezone.utc)
        + timedelta(minutes=RESERVATION_WINDOW_MINUTES),
    )
    db.add(order)
    await db.flush()

    for oi in order_items_to_create:
        oi.order_id = order.id
        db.add(oi)

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=None,
            to_status=OrderStatus.RESERVED,
            changed_by=user_id,
            reason="Order created and inventory reserved at checkout",
        )
    )

    await db.execute(delete(CartItem).where(CartItem.cart_id == cart.id))
    await db.commit()
    return await _load_order(db, order.id)  # type: ignore[return-value]


async def list_customer_orders(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> list[Order]:
    """List orders belonging to a customer."""
    result = await db.execute(
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.status_history))
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
    )
    return list(result.scalars().all())


async def get_customer_order_or_404(
    db: AsyncSession,
    order_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Order:
    """Retrieve a customer's order or raise 404."""
    order = await _load_order(db, order_id)
    if not order or order.user_id != user_id:
        raise AppException(
            message="Order not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="ORDER_NOT_FOUND",
        )
    return order


async def _release_reserved_inventory(db: AsyncSession, order: Order) -> None:
    for item in order.items:
        inv_res = await db.execute(
            select(Inventory)
            .where(Inventory.car_id == item.car_id)
            .with_for_update()
        )
        inv = inv_res.scalar_one_or_none()
        if inv:
            inv.reserved_quantity = max(0, inv.reserved_quantity - item.quantity)
            await sync_car_availability_status(db, item.car_id)


async def cancel_customer_order(
    db: AsyncSession,
    order_id: uuid.UUID,
    user_id: uuid.UUID,
    reason: str | None = None,
) -> Order:
    """Cancel an eligible customer order and release reserved inventory."""
    order = await get_customer_order_or_404(db, order_id, user_id)
    if order.status not in CANCELLABLE_BY_CUSTOMER:
        raise AppException(
            message=f"Order in status {order.status.value} cannot be cancelled.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="ORDER_NOT_CANCELLABLE",
        )

    old_status = order.status
    order.status = OrderStatus.CANCELLED
    await _release_reserved_inventory(db, order)
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=old_status,
            to_status=OrderStatus.CANCELLED,
            changed_by=user_id,
            reason=reason or "Cancelled by customer",
        )
    )
    await db.commit()
    return await _load_order(db, order.id)  # type: ignore[return-value]


async def list_all_orders_admin(
    db: AsyncSession,
    *,
    order_status: OrderStatus | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Order]:
    """List all orders for admin management."""
    stmt = (
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.status_history))
        .order_by(Order.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    if order_status is not None:
        stmt = stmt.where(Order.status == order_status)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_order_admin_or_404(db: AsyncSession, order_id: uuid.UUID) -> Order:
    """Retrieve any order by ID (Admin)."""
    order = await _load_order(db, order_id)
    if not order:
        raise AppException(
            message="Order not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="ORDER_NOT_FOUND",
        )
    return order


async def update_order_status_admin(
    db: AsyncSession,
    order_id: uuid.UUID,
    new_status: OrderStatus,
    *,
    actor_id: uuid.UUID,
    reason: str | None = None,
) -> Order:
    """Transition an order's status with strict state-machine validation."""
    order = await get_order_admin_or_404(db, order_id)
    allowed = VALID_STATUS_TRANSITIONS.get(order.status, set())
    if new_status not in allowed:
        raise AppException(
            message=f"Invalid status transition from {order.status.value} to {new_status.value}.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_STATUS_TRANSITION",
        )

    old_status = order.status
    order.status = new_status

    if new_status in {OrderStatus.CANCELLED, OrderStatus.EXPIRED}:
        await _release_reserved_inventory(db, order)

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=old_status,
            to_status=new_status,
            changed_by=actor_id,
            reason=reason,
        )
    )
    await record_audit_log(
        db,
        actor_id=actor_id,
        action="UPDATE_ORDER_STATUS",
        entity_type="Order",
        entity_id=str(order.id),
        details=f"{old_status.value} -> {new_status.value}",
    )
    await db.commit()
    return await _load_order(db, order.id)  # type: ignore[return-value]
