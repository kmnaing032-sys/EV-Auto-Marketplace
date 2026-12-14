import uuid

from fastapi import status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.crud.car import get_car_by_id
from app.models.vehicle_image import VehicleImage
from app.schemas.vehicle_image import VehicleImageCreate


async def list_car_images(
    db: AsyncSession,
    car_id: uuid.UUID,
) -> list[VehicleImage]:
    """List all images for a vehicle ordered by primary status and display_order."""
    result = await db.execute(
        select(VehicleImage)
        .where(VehicleImage.car_id == car_id)
        .order_by(VehicleImage.is_primary.desc(), VehicleImage.display_order.asc())
    )
    return list(result.scalars().all())


async def add_car_image(
    db: AsyncSession,
    car_id: uuid.UUID,
    payload: VehicleImageCreate,
) -> VehicleImage:
    """Attach an image to an EV car."""
    car = await get_car_by_id(db, car_id)
    if not car:
        raise AppException(
            message="EV car not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CAR_NOT_FOUND",
        )

    if payload.is_primary:
        await db.execute(
            update(VehicleImage)
            .where(VehicleImage.car_id == car_id, VehicleImage.is_primary.is_(True))
            .values(is_primary=False)
        )

    image = VehicleImage(
        car_id=car_id,
        image_url=str(payload.image_url),
        is_primary=payload.is_primary,
        display_order=payload.display_order,
    )
    db.add(image)
    await db.commit()
    await db.refresh(image)
    return image


async def set_primary_car_image(
    db: AsyncSession,
    car_id: uuid.UUID,
    image_id: uuid.UUID,
) -> VehicleImage:
    """Set a specific image as the primary image for a vehicle."""
    result = await db.execute(
        select(VehicleImage).where(
            VehicleImage.id == image_id,
            VehicleImage.car_id == car_id,
        )
    )
    image = result.scalar_one_or_none()
    if not image:
        raise AppException(
            message="Vehicle image not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="IMAGE_NOT_FOUND",
        )

    await db.execute(
        update(VehicleImage)
        .where(VehicleImage.car_id == car_id, VehicleImage.is_primary.is_(True))
        .values(is_primary=False)
    )
    image.is_primary = True
    await db.commit()
    await db.refresh(image)
    return image


async def update_car_image_order(
    db: AsyncSession,
    car_id: uuid.UUID,
    image_id: uuid.UUID,
    display_order: int,
) -> VehicleImage:
    """Update the display order of a vehicle image."""
    result = await db.execute(
        select(VehicleImage).where(
            VehicleImage.id == image_id,
            VehicleImage.car_id == car_id,
        )
    )
    image = result.scalar_one_or_none()
    if not image:
        raise AppException(
            message="Vehicle image not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="IMAGE_NOT_FOUND",
        )

    image.display_order = display_order
    await db.commit()
    await db.refresh(image)
    return image


async def delete_car_image(
    db: AsyncSession,
    car_id: uuid.UUID,
    image_id: uuid.UUID,
) -> None:
    """Delete a vehicle image."""
    result = await db.execute(
        select(VehicleImage).where(
            VehicleImage.id == image_id,
            VehicleImage.car_id == car_id,
        )
    )
    image = result.scalar_one_or_none()
    if not image:
        raise AppException(
            message="Vehicle image not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="IMAGE_NOT_FOUND",
        )

    await db.delete(image)
    await db.commit()
