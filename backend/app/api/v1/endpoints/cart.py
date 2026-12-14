import uuid

from fastapi import APIRouter, status

from app.database.dependencies import DbSession
from app.schemas.auth import MessageResponse
from app.schemas.cart import CartItemAddRequest, CartItemUpdateRequest, CartResponse
from app.services.auth.dependencies import CustomerUser
from app.services.orders.cart_service import (
    add_item_to_cart,
    clear_customer_cart,
    get_customer_cart,
    remove_cart_item,
    update_cart_item,
)

router = APIRouter(prefix="/cart", tags=["Shopping Cart"])


@router.get(
    "",
    response_model=CartResponse,
    status_code=status.HTTP_200_OK,
    summary="View customer shopping cart",
)
async def view_cart(customer: CustomerUser, db: DbSession) -> CartResponse:
    """Return the authenticated customer's cart with backend-calculated totals."""
    return await get_customer_cart(db, customer.id)


@router.post(
    "/items",
    response_model=CartResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add EV car to cart",
)
async def add_to_cart(
    payload: CartItemAddRequest,
    customer: CustomerUser,
    db: DbSession,
) -> CartResponse:
    """Add an available EV car to the customer's cart."""
    return await add_item_to_cart(db, customer.id, payload.car_id, payload.quantity)


@router.patch(
    "/items/{car_id}",
    response_model=CartResponse,
    status_code=status.HTTP_200_OK,
    summary="Update cart item quantity",
)
async def update_cart_quantity(
    car_id: uuid.UUID,
    payload: CartItemUpdateRequest,
    customer: CustomerUser,
    db: DbSession,
) -> CartResponse:
    """Update quantity of an EV car in the customer's cart."""
    return await update_cart_item(db, customer.id, car_id, payload.quantity)


@router.delete(
    "/items/{car_id}",
    response_model=CartResponse,
    status_code=status.HTTP_200_OK,
    summary="Remove EV car from cart",
)
async def remove_from_cart(
    car_id: uuid.UUID,
    customer: CustomerUser,
    db: DbSession,
) -> CartResponse:
    """Remove an EV car from the customer's cart."""
    return await remove_cart_item(db, customer.id, car_id)


@router.delete(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Clear shopping cart",
)
async def clear_cart(customer: CustomerUser, db: DbSession) -> MessageResponse:
    """Remove all items from the customer's cart."""
    await clear_customer_cart(db, customer.id)
    return MessageResponse(message="Shopping cart cleared.")
