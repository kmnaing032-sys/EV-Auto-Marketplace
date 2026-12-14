import uuid
from decimal import Decimal

from pydantic import BaseModel, Field


class CartItemAddRequest(BaseModel):
    """Request to add an EV car to the shopping cart."""

    car_id: uuid.UUID
    quantity: int = Field(default=1, ge=1, le=10)


class CartItemUpdateRequest(BaseModel):
    """Request to update quantity of a cart item."""

    quantity: int = Field(..., ge=1, le=10)


class CartItemResponse(BaseModel):
    """Cart item with backend-calculated pricing."""

    id: uuid.UUID
    car_id: uuid.UUID
    model_name: str
    slug: str
    unit_price: Decimal
    quantity: int
    subtotal: Decimal


class CartResponse(BaseModel):
    """Customer shopping cart with backend-calculated total."""

    id: uuid.UUID
    items: list[CartItemResponse]
    total_items: int
    total_amount: Decimal
