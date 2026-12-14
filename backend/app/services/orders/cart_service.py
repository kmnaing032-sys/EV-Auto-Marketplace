import uuid
from decimal import Decimal

from fastapi import status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppException
from app.models.car import CarStatus, EVCar
from app.models.cart import Cart, CartItem
from app.models.inventory import Inventory
from app.schemas.cart import CartItemResponse, CartResponse


async def _get_or_create_cart(db: AsyncSession, user_id: uuid.UUID) -> Cart:
    result = await db.execute(
        select(Cart)
        .options(selectinload(Cart.items).selectinload(CartItem.car))
        .where(Cart.user_id == user_id)
    )
    cart = result.scalar_one_or_none()
    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        await db.flush()
        result = await db.execute(
            select(Cart)
            .options(selectinload(Cart.items).selectinload(CartItem.car))
            .where(Cart.user_id == user_id)
        )
        cart = result.scalar_one()
    return cart


async def _reload_cart(db: AsyncSession, cart_id: uuid.UUID) -> Cart:
    result = await db.execute(
        select(Cart)
        .options(selectinload(Cart.items).selectinload(CartItem.car))
        .where(Cart.id == cart_id)
        .execution_options(populate_existing=True)
    )
    return result.scalar_one()


async def _validate_car_availability(
    db: AsyncSession,
    car_id: uuid.UUID,
    quantity: int,
) -> EVCar:
    car_res = await db.execute(select(EVCar).where(EVCar.id == car_id))
    car = car_res.scalar_one_or_none()
    if not car:
        raise AppException(
            message="EV car not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CAR_NOT_FOUND",
        )
    if car.status != CarStatus.AVAILABLE:
        raise AppException(
            message="This EV car is not available for purchase.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="CAR_UNAVAILABLE",
        )

    inv_res = await db.execute(select(Inventory).where(Inventory.car_id == car_id))
    inv = inv_res.scalar_one_or_none()
    available = (
        (inv.stock_quantity - inv.reserved_quantity - inv.sold_quantity) if inv else 0
    )
    if available < quantity:
        raise AppException(
            message="Insufficient vehicle inventory available.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INSUFFICIENT_INVENTORY",
        )
    return car


def build_cart_response(cart: Cart) -> CartResponse:
    """Compute cart item subtotals and total_amount on the backend."""
    items_out: list[CartItemResponse] = []
    total_amount = Decimal("0.00")
    total_items = 0

    for item in cart.items:
        unit_price = item.car.price
        subtotal = unit_price * item.quantity
        total_amount += subtotal
        total_items += item.quantity
        items_out.append(
            CartItemResponse(
                id=item.id,
                car_id=item.car_id,
                model_name=item.car.model_name,
                slug=item.car.slug,
                unit_price=unit_price,
                quantity=item.quantity,
                subtotal=subtotal,
            )
        )

    return CartResponse(
        id=cart.id,
        items=items_out,
        total_items=total_items,
        total_amount=total_amount,
    )


async def get_customer_cart(db: AsyncSession, user_id: uuid.UUID) -> CartResponse:
    """Get or create the customer's cart and return backend-calculated totals."""
    cart = await _get_or_create_cart(db, user_id)
    await db.commit()
    cart = await _reload_cart(db, cart.id)
    return build_cart_response(cart)


async def add_item_to_cart(
    db: AsyncSession,
    user_id: uuid.UUID,
    car_id: uuid.UUID,
    quantity: int,
) -> CartResponse:
    """Add an available EV car to the customer's cart, preventing duplicates."""
    await _validate_car_availability(db, car_id, quantity)
    cart = await _get_or_create_cart(db, user_id)

    existing = await db.execute(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.car_id == car_id,
        )
    )
    if existing.scalar_one_or_none():
        raise AppException(
            message="This vehicle is already in your cart.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="CAR_ALREADY_IN_CART",
        )

    db.add(CartItem(cart_id=cart.id, car_id=car_id, quantity=quantity))
    await db.commit()
    cart = await _reload_cart(db, cart.id)
    return build_cart_response(cart)


async def update_cart_item(
    db: AsyncSession,
    user_id: uuid.UUID,
    car_id: uuid.UUID,
    quantity: int,
) -> CartResponse:
    """Update quantity of a cart item after revalidating availability."""
    await _validate_car_availability(db, car_id, quantity)
    cart = await _get_or_create_cart(db, user_id)

    result = await db.execute(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.car_id == car_id,
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise AppException(
            message="Vehicle not found in cart.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CART_ITEM_NOT_FOUND",
        )

    item.quantity = quantity
    await db.commit()
    cart = await _reload_cart(db, cart.id)
    return build_cart_response(cart)


async def remove_cart_item(
    db: AsyncSession,
    user_id: uuid.UUID,
    car_id: uuid.UUID,
) -> CartResponse:
    """Remove a vehicle from the customer's cart."""
    cart = await _get_or_create_cart(db, user_id)
    result = await db.execute(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.car_id == car_id,
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise AppException(
            message="Vehicle not found in cart.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CART_ITEM_NOT_FOUND",
        )

    await db.delete(item)
    await db.commit()
    cart = await _reload_cart(db, cart.id)
    return build_cart_response(cart)


async def clear_customer_cart(db: AsyncSession, user_id: uuid.UUID) -> None:
    """Remove all items from the customer's cart."""
    cart = await _get_or_create_cart(db, user_id)
    await db.execute(delete(CartItem).where(CartItem.cart_id == cart.id))
    await db.commit()
