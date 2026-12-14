import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.payment import PaymentStatus


class PaymentInitiateRequest(BaseModel):
    """Request to initiate online payment for an order."""

    order_id: uuid.UUID
    payment_method: str = Field(default="CARD", min_length=2, max_length=50)
    provider: str = Field(default="sandbox", min_length=2, max_length=50)


class PaymentInitiateResponse(BaseModel):
    """Safe checkout session response returned to the client."""

    payment_id: uuid.UUID
    order_id: uuid.UUID
    provider: str
    transaction_id: str
    checkout_url: str
    amount: Decimal
    currency: str
    status: PaymentStatus


class PaymentResponse(BaseModel):
    """Payment transaction response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_id: uuid.UUID
    payment_method: str
    provider: str
    transaction_id: str | None
    amount: Decimal
    currency: str
    payment_status: PaymentStatus
    verified_at: datetime | None
    created_at: datetime
    updated_at: datetime


class RefundRequest(BaseModel):
    """Admin refund request."""

    reason: str | None = Field(default=None, max_length=500)
