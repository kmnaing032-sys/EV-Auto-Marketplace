import enum
import uuid
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class CarBodyType(str, enum.Enum):
    """Supported EV body types."""

    SEDAN = "SEDAN"
    SUV = "SUV"
    HATCHBACK = "HATCHBACK"
    COUPE = "COUPE"
    CROSSOVER = "CROSSOVER"
    TRUCK = "TRUCK"
    VAN = "VAN"
    OTHER = "OTHER"


class CarCondition(str, enum.Enum):
    """Vehicle condition."""

    NEW = "NEW"
    USED = "USED"
    CERTIFIED_PRE_OWNED = "CERTIFIED_PRE_OWNED"


class CarStatus(str, enum.Enum):
    """Vehicle availability status."""

    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    SOLD = "SOLD"
    INACTIVE = "INACTIVE"


class EVCar(Base, TimestampMixin):
    """Electric Vehicle (EV) car model."""

    __tablename__ = "ev_cars"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    brand_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ev_brands.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    model_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(
        String(180),
        unique=True,
        index=True,
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    manufacturing_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        index=True,
    )

    # EV-specific technical specifications
    battery_capacity: Mapped[Decimal] = mapped_column(
        Numeric(6, 2),
        nullable=False,
        comment="Battery capacity in kWh",
    )
    driving_range: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
        comment="Driving range in km",
    )
    motor_power: Mapped[Decimal] = mapped_column(
        Numeric(7, 2),
        nullable=False,
        comment="Motor power in kW",
    )
    acceleration: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 2),
        nullable=True,
        comment="0-100 km/h acceleration in seconds",
    )
    top_speed: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        comment="Top speed in km/h",
    )
    charging_time: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="Charging time description (e.g. 30 min 10-80% DC)",
    )

    # General vehicle attributes
    seating_capacity: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    body_type: Mapped[CarBodyType] = mapped_column(
        Enum(CarBodyType, name="car_body_type_enum"),
        nullable=False,
        index=True,
    )
    transmission: Mapped[str] = mapped_column(
        String(50),
        default="Single-Speed Automatic",
        nullable=False,
    )
    color: Mapped[str] = mapped_column(String(50), nullable=False)
    condition: Mapped[CarCondition] = mapped_column(
        Enum(CarCondition, name="car_condition_enum"),
        default=CarCondition.NEW,
        nullable=False,
        index=True,
    )
    status: Mapped[CarStatus] = mapped_column(
        Enum(CarStatus, name="car_status_enum"),
        default=CarStatus.AVAILABLE,
        nullable=False,
        index=True,
    )
    is_featured: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
    )

    # Relationships
    brand = relationship("EVBrand", lazy="selectin")
