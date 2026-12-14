import uuid
from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Inventory(Base):
    """Vehicle inventory tracking model with database-level integrity guards."""

    __tablename__ = "inventories"
    __table_args__ = (
        CheckConstraint("stock_quantity >= 0", name="stock_non_negative"),
        CheckConstraint("reserved_quantity >= 0", name="reserved_non_negative"),
        CheckConstraint("sold_quantity >= 0", name="sold_non_negative"),
        CheckConstraint(
            "reserved_quantity <= stock_quantity",
            name="reserved_lte_stock",
        ),
    )

    car_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ev_cars.id", ondelete="CASCADE"),
        primary_key=True,
    )
    stock_quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    reserved_quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sold_quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    car = relationship("EVCar", lazy="selectin")
