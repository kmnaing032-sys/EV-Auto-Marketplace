import asyncio
import io
import uuid

import cloudinary
import cloudinary.uploader
from fastapi import status

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging import logger


def _configure_cloudinary() -> None:
    if (
        not settings.CLOUDINARY_CLOUD_NAME
        or not settings.CLOUDINARY_API_KEY
        or not settings.CLOUDINARY_API_SECRET
    ):
        raise AppException(
            message="Cloudinary image storage is not configured on the server.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="CLOUDINARY_NOT_CONFIGURED",
        )

    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
        secure=True,
    )


async def upload_vehicle_image(
    file_bytes: bytes,
    *,
    car_id: uuid.UUID,
) -> dict[str, str]:
    """Upload a validated image to Cloudinary and return secure_url and public_id."""
    _configure_cloudinary()
    public_id = f"car_{car_id}_{uuid.uuid4().hex[:12]}"

    try:
        result = await asyncio.to_thread(
            cloudinary.uploader.upload,
            io.BytesIO(file_bytes),
            folder=settings.CLOUDINARY_FOLDER,
            public_id=public_id,
            resource_type="image",
            overwrite=False,
        )
    except Exception as exc:
        logger.exception("Cloudinary upload failed for car_id=%s", car_id)
        raise AppException(
            message="Failed to upload image to cloud storage.",
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="CLOUDINARY_UPLOAD_FAILED",
        ) from exc

    secure_url = result.get("secure_url")
    returned_public_id = result.get("public_id")
    if not secure_url or not returned_public_id:
        raise AppException(
            message="Cloud storage returned an incomplete upload response.",
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="CLOUDINARY_INVALID_RESPONSE",
        )

    return {
        "secure_url": str(secure_url),
        "public_id": str(returned_public_id),
    }


async def delete_vehicle_image(public_id: str) -> None:
    """Delete an image from Cloudinary by public_id (best-effort cleanup)."""
    if not public_id:
        return
    try:
        _configure_cloudinary()
        await asyncio.to_thread(
            cloudinary.uploader.destroy,
            public_id,
            resource_type="image",
        )
    except Exception:
        logger.warning("Failed to delete Cloudinary asset public_id=%s", public_id)
