import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus


class CheckoutRequest(BaseModel):
    """Checkout request to create an order from the customer's cart."""

    shipping_address: str = Field(..., min_length=5, max_length=1000)
    contact_phone: str = Field(..., min_length=7, max_length=30)
    notes: str | None = Field(default=None, max_length=1000)


class OrderStatusUpdateRequest(BaseModel):
    """Admin request to transition an order's status."""

    status: OrderStatus
    reason: str | None = Field(default=None, max_length=500)


class OrderCancelRequest(BaseModel):
    """Customer/admin request to cancel an order."""

    reason: str | None = Field(default=None, max_length=500)


class OrderItemResponse(BaseModel):
    """Immutable order item snapshot response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    car_id: uuid.UUID
    brand_name: str
    model_name: str
    manufacturing_year: int
    color: str
    unit_price: Decimal
    quantity: int
    subtotal: Decimal


class OrderStatusHistoryResponse(BaseModel):
    """Order status transition history entry."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    from_status: OrderStatus | None
    to_status: OrderStatus
    changed_by: uuid.UUID | None
    reason: str | None
    created_at: datetime


class OrderResponse(BaseModel):
    """Order response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_number: str
    user_id: uuid.UUID
    status: OrderStatus
    total_amount: Decimal
    currency: str
    shipping_address: str
    contact_phone: str
    notes: str | None
    reservation_expires_at: datetime | None
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemResponse] = []
    status_history: list[OrderStatusHistoryResponse] = []
