import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class VehicleImageCreate(BaseModel):
    """Schema for adding a vehicle image URL."""

    image_url: HttpUrl
    is_primary: bool = False
    display_order: int = Field(default=0, ge=0, le=100)


class VehicleImageOrderUpdate(BaseModel):
    """Schema for updating image display order."""

    display_order: int = Field(..., ge=0, le=100)


class VehicleImageResponse(BaseModel):
    """Vehicle image response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    car_id: uuid.UUID
    image_url: str
    is_primary: bool
    display_order: int
    created_at: datetime
