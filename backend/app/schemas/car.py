import uuid
from datetime import datetime, timezone
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.car import CarBodyType, CarCondition, CarStatus


class CarCreate(BaseModel):
    """Schema for creating a new EV car (Admin only)."""

    brand_id: uuid.UUID
    model_name: str = Field(..., min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    manufacturing_year: int = Field(..., ge=2005)
    price: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)

    # EV-specific specifications
    battery_capacity: Decimal = Field(..., gt=0, max_digits=6, decimal_places=2)
    driving_range: int = Field(..., gt=0, le=3000)
    motor_power: Decimal = Field(..., gt=0, max_digits=7, decimal_places=2)
    acceleration: Decimal | None = Field(default=None, gt=0, max_digits=4, decimal_places=2)
    top_speed: int | None = Field(default=None, gt=0, le=600)
    charging_time: str | None = Field(default=None, max_length=100)

    seating_capacity: int = Field(default=5, ge=1, le=12)
    body_type: CarBodyType
    transmission: str = Field(default="Single-Speed Automatic", max_length=50)
    color: str = Field(..., min_length=1, max_length=50)
    condition: CarCondition = CarCondition.NEW
    is_featured: bool = False
    stock_quantity: int = Field(default=1, ge=1, le=1000)

    @field_validator("manufacturing_year")
    @classmethod
    def validate_year(cls, v: int) -> int:
        max_year = datetime.now(timezone.utc).year + 2
        if v > max_year:
            raise ValueError(f"Manufacturing year cannot exceed {max_year}")
        return v


class CarUpdate(BaseModel):
    """Schema for updating an EV car."""

    brand_id: uuid.UUID | None = None
    model_name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    manufacturing_year: int | None = Field(default=None, ge=2005)
    price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    battery_capacity: Decimal | None = Field(default=None, gt=0, max_digits=6, decimal_places=2)
    driving_range: int | None = Field(default=None, gt=0, le=3000)
    motor_power: Decimal | None = Field(default=None, gt=0, max_digits=7, decimal_places=2)
    acceleration: Decimal | None = Field(default=None, gt=0, max_digits=4, decimal_places=2)
    top_speed: int | None = Field(default=None, gt=0, le=600)
    charging_time: str | None = Field(default=None, max_length=100)
    seating_capacity: int | None = Field(default=None, ge=1, le=12)
    body_type: CarBodyType | None = None
    transmission: str | None = Field(default=None, max_length=50)
    color: str | None = Field(default=None, min_length=1, max_length=50)
    condition: CarCondition | None = None
    status: CarStatus | None = None
    is_featured: bool | None = None


class CarResponse(BaseModel):
    """EV car response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    brand_id: uuid.UUID
    model_name: str
    slug: str
    description: str | None
    manufacturing_year: int
    price: Decimal
    battery_capacity: Decimal
    driving_range: int
    motor_power: Decimal
    acceleration: Decimal | None
    top_speed: int | None
    charging_time: str | None
    seating_capacity: int
    body_type: CarBodyType
    transmission: str
    color: str
    condition: CarCondition
    status: CarStatus
    is_featured: bool
    created_at: datetime
    updated_at: datetime
