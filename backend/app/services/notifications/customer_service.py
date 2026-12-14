import uuid
from datetime import datetime, timezone

from fastapi import status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.crud.car import get_car_by_id
from app.models.address import Address
from app.models.favorite import Favorite
from app.models.notification import Notification
from app.models.test_drive import TestDriveBooking, TestDriveStatus
from app.schemas.customer import AddressCreate, TestDriveCreate


async def list_addresses(db: AsyncSession, user_id: uuid.UUID) -> list[Address]:
    res = await db.execute(
        select(Address)
        .where(Address.user_id == user_id)
        .order_by(Address.is_default.desc(), Address.created_at.desc())
    )
    return list(res.scalars().all())


async def create_address(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: AddressCreate,
) -> Address:
    if payload.is_default:
        await db.execute(
            update(Address)
            .where(Address.user_id == user_id, Address.is_default.is_(True))
            .values(is_default=False)
        )
    addr = Address(user_id=user_id, **payload.model_dump())
    db.add(addr)
    await db.commit()
    await db.refresh(addr)
    return addr


async def delete_address(
    db: AsyncSession,
    user_id: uuid.UUID,
    address_id: uuid.UUID,
) -> None:
    res = await db.execute(
        select(Address).where(Address.id == address_id, Address.user_id == user_id)
    )
    addr = res.scalar_one_or_none()
    if not addr:
        raise AppException(
            message="Address not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="ADDRESS_NOT_FOUND",
        )
    await db.delete(addr)
    await db.commit()


async def list_favorites(db: AsyncSession, user_id: uuid.UUID) -> list[Favorite]:
    res = await db.execute(
        select(Favorite)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc())
    )
    return list(res.scalars().all())


async def add_favorite(
    db: AsyncSession,
    user_id: uuid.UUID,
    car_id: uuid.UUID,
) -> Favorite:
    car = await get_car_by_id(db, car_id)
    if not car:
        raise AppException(
            message="EV car not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CAR_NOT_FOUND",
        )
    existing = await db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.car_id == car_id)
    )
    fav = existing.scalar_one_or_none()
    if fav:
        return fav
    fav = Favorite(user_id=user_id, car_id=car_id)
    db.add(fav)
    await db.commit()
    await db.refresh(fav)
    return fav


async def remove_favorite(
    db: AsyncSession,
    user_id: uuid.UUID,
    car_id: uuid.UUID,
) -> None:
    res = await db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.car_id == car_id)
    )
    fav = res.scalar_one_or_none()
    if not fav:
        raise AppException(
            message="Favorite not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="FAVORITE_NOT_FOUND",
        )
    await db.delete(fav)
    await db.commit()


async def create_test_drive(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: TestDriveCreate,
) -> TestDriveBooking:
    car = await get_car_by_id(db, payload.car_id)
    if not car:
        raise AppException(
            message="EV car not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CAR_NOT_FOUND",
        )
    scheduled = payload.scheduled_at
    if scheduled.tzinfo is None:
        scheduled = scheduled.replace(tzinfo=timezone.utc)
    if scheduled <= datetime.now(timezone.utc):
        raise AppException(
            message="Test drive must be scheduled in the future.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_SCHEDULE_TIME",
        )
    booking = TestDriveBooking(
        user_id=user_id,
        car_id=payload.car_id,
        scheduled_at=scheduled,
        status=TestDriveStatus.PENDING,
        notes=payload.notes,
    )
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking


async def list_customer_test_drives(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> list[TestDriveBooking]:
    res = await db.execute(
        select(TestDriveBooking)
        .where(TestDriveBooking.user_id == user_id)
        .order_by(TestDriveBooking.scheduled_at.desc())
    )
    return list(res.scalars().all())


async def update_test_drive_status_admin(
    db: AsyncSession,
    booking_id: uuid.UUID,
    new_status: TestDriveStatus,
) -> TestDriveBooking:
    res = await db.execute(
        select(TestDriveBooking).where(TestDriveBooking.id == booking_id)
    )
    booking = res.scalar_one_or_none()
    if not booking:
        raise AppException(
            message="Test drive booking not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="BOOKING_NOT_FOUND",
        )
    booking.status = new_status
    await db.commit()
    await db.refresh(booking)
    return booking


async def list_notifications(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> list[Notification]:
    res = await db.execute(
        select(Notification)
        .where(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
    )
    return list(res.scalars().all())


async def mark_notification_read(
    db: AsyncSession,
    user_id: uuid.UUID,
    notification_id: uuid.UUID,
) -> Notification:
    res = await db.execute(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        )
    )
    notif = res.scalar_one_or_none()
    if not notif:
        raise AppException(
            message="Notification not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOTIFICATION_NOT_FOUND",
        )
    notif.is_read = True
    await db.commit()
    await db.refresh(notif)
    return notif
