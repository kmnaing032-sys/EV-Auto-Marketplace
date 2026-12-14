import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BrandCreate(BaseModel):
    """Schema for creating a new EV brand."""

    name: str = Field(..., min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    logo_url: str | None = Field(default=None, max_length=500)
    is_active: bool = True


class BrandUpdate(BaseModel):
    """Schema for updating an existing EV brand."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    logo_url: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None


class BrandResponse(BaseModel):
    """EV brand response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    logo_url: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
