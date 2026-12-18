import uuid

from fastapi import APIRouter, File, Query, UploadFile, status

from app.database.dependencies import DbSession
from app.schemas.auth import MessageResponse
from app.schemas.car import CarCreate, CarResponse, CarUpdate
from app.schemas.vehicle_image import (
    VehicleImageCreate,
    VehicleImageOrderUpdate,
    VehicleImageResponse,
)
from app.services.auth.dependencies import AdminUser
from app.services.vehicles.car_service import (
    archive_car,
    create_car,
    delete_car,
    get_car_or_404,
    list_cars_admin,
    update_car,
)
from app.services.vehicles.image_service import (
    add_car_image,
    delete_car_image,
    list_car_images,
    set_primary_car_image,
    update_car_image_order,
    upload_car_primary_image,
)

router = APIRouter(prefix="/cars", tags=["EV Vehicles"])


@router.post(
    "",
    response_model=CarResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create EV vehicle (Admin)",
)
async def create_ev_car(
    payload: CarCreate,
    admin: AdminUser,
    db: DbSession,
) -> CarResponse:
    """Create a new EV vehicle with initial inventory (Admin only)."""
    car = await create_car(db, payload, actor_id=admin.id)
    return CarResponse.model_validate(car)


@router.get(
    "/{car_id}/images",
    response_model=list[VehicleImageResponse],
    status_code=status.HTTP_200_OK,
    summary="List vehicle images",
)
async def get_vehicle_images(
    car_id: uuid.UUID,
    db: DbSession,
) -> list[VehicleImageResponse]:
    """List all images for an EV vehicle (public)."""
    images = await list_car_images(db, car_id)
    return [VehicleImageResponse.model_validate(img) for img in images]


@router.post(
    "/{car_id}/images/upload",
    response_model=VehicleImageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload primary vehicle image (Admin)",
)
async def upload_vehicle_image_endpoint(
    car_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
    image: UploadFile = File(...),
) -> VehicleImageResponse:
    """Upload a single primary image file to Cloudinary and save its URL (Admin only)."""
    file_bytes = await image.read()
    saved = await upload_car_primary_image(
        db,
        car_id,
        file_bytes=file_bytes,
        content_type=image.content_type,
    )
    return VehicleImageResponse.model_validate(saved)


@router.post(
    "/{car_id}/images",
    response_model=VehicleImageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add vehicle image (Admin)",
)
async def add_vehicle_image(
    car_id: uuid.UUID,
    payload: VehicleImageCreate,
    admin: AdminUser,
    db: DbSession,
) -> VehicleImageResponse:
    """Attach an image URL to an EV vehicle (Admin only)."""
    image = await add_car_image(db, car_id, payload)
    return VehicleImageResponse.model_validate(image)


@router.patch(
    "/{car_id}/images/{image_id}/primary",
    response_model=VehicleImageResponse,
    status_code=status.HTTP_200_OK,
    summary="Set primary vehicle image (Admin)",
)
async def set_primary_image(
    car_id: uuid.UUID,
    image_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
) -> VehicleImageResponse:
    """Mark an image as the primary image for the vehicle (Admin only)."""
    image = await set_primary_car_image(db, car_id, image_id)
    return VehicleImageResponse.model_validate(image)


@router.patch(
    "/{car_id}/images/{image_id}/order",
    response_model=VehicleImageResponse,
    status_code=status.HTTP_200_OK,
    summary="Update vehicle image display order (Admin)",
)
async def update_image_order(
    car_id: uuid.UUID,
    image_id: uuid.UUID,
    payload: VehicleImageOrderUpdate,
    admin: AdminUser,
    db: DbSession,
) -> VehicleImageResponse:
    """Update the display order of a vehicle image (Admin only)."""
    image = await update_car_image_order(db, car_id, image_id, payload.display_order)
    return VehicleImageResponse.model_validate(image)


@router.delete(
    "/{car_id}/images/{image_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete vehicle image (Admin)",
)
async def delete_vehicle_image(
    car_id: uuid.UUID,
    image_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
) -> MessageResponse:
    """Delete a vehicle image (Admin only)."""
    await delete_car_image(db, car_id, image_id)
    return MessageResponse(message="Vehicle image deleted successfully.")


@router.get(
    "",
    response_model=list[CarResponse],
    status_code=status.HTTP_200_OK,
    summary="List all EV vehicles (Admin)",
)
async def list_ev_cars_admin(
    admin: AdminUser,
    db: DbSession,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[CarResponse]:
    """List all EV vehicles including inactive/sold (Admin only)."""
    cars = await list_cars_admin(db, limit=limit, offset=offset)
    return [CarResponse.model_validate(c) for c in cars]


@router.get(
    "/{car_id}",
    response_model=CarResponse,
    status_code=status.HTTP_200_OK,
    summary="Get EV vehicle details (Admin)",
)
async def get_ev_car_admin(
    car_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
) -> CarResponse:
    """Retrieve EV vehicle details by ID (Admin only)."""
    car = await get_car_or_404(db, car_id)
    return CarResponse.model_validate(car)


@router.patch(
    "/{car_id}",
    response_model=CarResponse,
    status_code=status.HTTP_200_OK,
    summary="Update EV vehicle (Admin)",
)
async def update_ev_car(
    car_id: uuid.UUID,
    payload: CarUpdate,
    admin: AdminUser,
    db: DbSession,
) -> CarResponse:
    """Update EV vehicle details (Admin only)."""
    car = await update_car(db, car_id, payload, actor_id=admin.id)
    return CarResponse.model_validate(car)


@router.post(
    "/{car_id}/archive",
    response_model=CarResponse,
    status_code=status.HTTP_200_OK,
    summary="Archive EV vehicle (Admin)",
)
async def archive_ev_car(
    car_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
) -> CarResponse:
    """Archive an EV vehicle by setting status to INACTIVE (Admin only)."""
    car = await archive_car(db, car_id, actor_id=admin.id)
    return CarResponse.model_validate(car)


@router.delete(
    "/{car_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete EV vehicle (Admin)",
)
async def delete_ev_car(
    car_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
) -> MessageResponse:
    """Delete an EV vehicle if no orders reference it (Admin only)."""
    await delete_car(db, car_id, actor_id=admin.id)
    return MessageResponse(message="EV vehicle deleted successfully.")
