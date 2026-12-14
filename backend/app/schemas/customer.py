import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.test_drive import TestDriveStatus


class AddressCreate(BaseModel):
    label: str = Field(default="Home", min_length=1, max_length=50)
    recipient_name: str = Field(..., min_length=2, max_length=150)
    phone: str = Field(..., min_length=7, max_length=30)
    street_address: str = Field(..., min_length=3, max_length=255)
    city: str = Field(..., min_length=2, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    postal_code: str | None = Field(default=None, max_length=30)
    country: str = Field(..., min_length=2, max_length=100)
    is_default: bool = False


class AddressResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    label: str
    recipient_name: str
    phone: str
    street_address: str
    city: str
    state: str | None
    postal_code: str | None
    country: str
    is_default: bool
    created_at: datetime


class FavoriteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    car_id: uuid.UUID
    created_at: datetime


class TestDriveCreate(BaseModel):
    car_id: uuid.UUID
    scheduled_at: datetime
    notes: str | None = Field(default=None, max_length=500)


class TestDriveStatusUpdate(BaseModel):
    status: TestDriveStatus


class TestDriveResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    car_id: uuid.UUID
    scheduled_at: datetime
    status: TestDriveStatus
    notes: str | None
    created_at: datetime


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime
