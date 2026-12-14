import uuid

from fastapi import APIRouter, Query, status

from app.database.dependencies import DbSession
from app.models.order import OrderStatus
from app.schemas.order import (
    CheckoutRequest,
    OrderCancelRequest,
    OrderResponse,
    OrderStatusUpdateRequest,
)
from app.services.auth.dependencies import AdminUser, CustomerUser
from app.services.orders.order_service import (
    cancel_customer_order,
    checkout_cart,
    get_customer_order_or_404,
    get_order_admin_or_404,
    list_all_orders_admin,
    list_customer_orders,
    update_order_status_admin,
)

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "/checkout",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Checkout shopping cart and reserve vehicles",
)
async def checkout(
    payload: CheckoutRequest,
    customer: CustomerUser,
    db: DbSession,
) -> OrderResponse:
    """Create an order from the customer's cart and reserve inventory atomically."""
    order = await checkout_cart(db, customer.id, payload)
    return OrderResponse.model_validate(order)


@router.get(
    "",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="List customer order history",
)
async def my_orders(customer: CustomerUser, db: DbSession) -> list[OrderResponse]:
    """Return all orders belonging to the authenticated customer."""
    orders = await list_customer_orders(db, customer.id)
    return [OrderResponse.model_validate(o) for o in orders]


@router.get(
    "/admin/all",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="List all orders (Admin)",
)
async def admin_list_orders(
    admin: AdminUser,
    db: DbSession,
    order_status: OrderStatus | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[OrderResponse]:
    """List all orders with optional status filter (Admin only)."""
    orders = await list_all_orders_admin(
        db, order_status=order_status, limit=limit, offset=offset
    )
    return [OrderResponse.model_validate(o) for o in orders]


@router.get(
    "/admin/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Get order details (Admin)",
)
async def admin_get_order(
    order_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
) -> OrderResponse:
    """Retrieve any order's details (Admin only)."""
    order = await get_order_admin_or_404(db, order_id)
    return OrderResponse.model_validate(order)


@router.patch(
    "/admin/{order_id}/status",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update order status (Admin)",
)
async def admin_update_order_status(
    order_id: uuid.UUID,
    payload: OrderStatusUpdateRequest,
    admin: AdminUser,
    db: DbSession,
) -> OrderResponse:
    """Transition an order's status (Admin only)."""
    order = await update_order_status_admin(
        db,
        order_id,
        payload.status,
        actor_id=admin.id,
        reason=payload.reason,
    )
    return OrderResponse.model_validate(order)


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Get customer order details",
)
async def get_my_order(
    order_id: uuid.UUID,
    customer: CustomerUser,
    db: DbSession,
) -> OrderResponse:
    """Retrieve a specific order belonging to the authenticated customer."""
    order = await get_customer_order_or_404(db, order_id, customer.id)
    return OrderResponse.model_validate(order)


@router.post(
    "/{order_id}/cancel",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Cancel eligible customer order",
)
async def cancel_my_order(
    order_id: uuid.UUID,
    payload: OrderCancelRequest,
    customer: CustomerUser,
    db: DbSession,
) -> OrderResponse:
    """Cancel an eligible order and release reserved inventory."""
    order = await cancel_customer_order(db, order_id, customer.id, payload.reason)
    return OrderResponse.model_validate(order)
