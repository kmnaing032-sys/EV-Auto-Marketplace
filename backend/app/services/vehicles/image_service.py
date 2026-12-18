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


ALLOWED_IMAGE_MIME_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/webp",
}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG", "WEBP"}


async def upload_car_primary_image(
    db: AsyncSession,
    car_id: uuid.UUID,
    *,
    file_bytes: bytes,
    content_type: str | None,
) -> VehicleImage:
    """Validate an uploaded image, store it in Cloudinary, and save as primary VehicleImage."""
    import io
    from PIL import Image, UnidentifiedImageError
    from app.core.config import settings
    from app.services.cloudinary_service import (
        delete_vehicle_image,
        upload_vehicle_image,
    )

    car = await get_car_by_id(db, car_id)
    if not car:
        raise AppException(
            message="EV car not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CAR_NOT_FOUND",
        )

    normalized_mime = (content_type or "").lower().split(";")[0].strip()
    if normalized_mime not in ALLOWED_IMAGE_MIME_TYPES:
        raise AppException(
            message="Unsupported image type. Allowed types: JPG, JPEG, PNG, WEBP.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_IMAGE_TYPE",
        )

    if not file_bytes:
        raise AppException(
            message="Uploaded image file is empty.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="EMPTY_FILE",
        )

    if len(file_bytes) > settings.MAX_IMAGE_UPLOAD_BYTES:
        raise AppException(
            message="Image file exceeds maximum allowed size of 5 MB.",
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            error_code="IMAGE_TOO_LARGE",
        )

    try:
        with Image.open(io.BytesIO(file_bytes)) as img:
            img.verify()
            img_format = (img.format or "").upper()
    except (UnidentifiedImageError, Exception) as exc:
        raise AppException(
            message="Invalid or corrupted image file.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_IMAGE_CONTENT",
        ) from exc

    if img_format not in ALLOWED_PIL_FORMATS:
        raise AppException(
            message="Unsupported image format. Allowed formats: JPEG, PNG, WEBP.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_IMAGE_CONTENT",
        )

    uploaded = await upload_vehicle_image(file_bytes, car_id=car_id)

    try:
        await db.execute(
            update(VehicleImage)
            .where(VehicleImage.car_id == car_id, VehicleImage.is_primary.is_(True))
            .values(is_primary=False)
        )
        image = VehicleImage(
            car_id=car_id,
            image_url=uploaded["secure_url"],
            is_primary=True,
            display_order=0,
        )
        db.add(image)
        await db.commit()
        await db.refresh(image)
        return image
    except Exception:
        await db.rollback()
        await delete_vehicle_image(uploaded["public_id"])
        raise
