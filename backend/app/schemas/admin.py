import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class DashboardSummaryResponse(BaseModel):
    total_users: int
    total_vehicles: int
    available_vehicles: int
    reserved_vehicles: int
    sold_vehicles: int
    total_orders: int
    pending_orders: int
    successful_payments: int
    total_revenue: Decimal


class UserStatusUpdateRequest(BaseModel):
    is_active: bool


class InventoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    car_id: uuid.UUID
    stock_quantity: int
    reserved_quantity: int
    sold_quantity: int
    updated_at: datetime


class InventoryUpdateRequest(BaseModel):
    stock_quantity: int = Field(..., ge=0, le=10000)


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    actor_id: uuid.UUID | None
    action: str
    entity_type: str
    entity_id: str | None
    details: str | None
    ip_address: str | None
    created_at: datetime
