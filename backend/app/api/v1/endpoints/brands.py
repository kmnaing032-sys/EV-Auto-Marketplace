import uuid

from fastapi import APIRouter, status

from app.database.dependencies import DbSession
from app.schemas.auth import MessageResponse
from app.schemas.brand import BrandCreate, BrandResponse, BrandUpdate
from app.services.auth.dependencies import AdminUser
from app.services.vehicles.brand_service import (
    create_brand,
    delete_brand,
    get_all_brands,
    get_brand_or_404,
    update_brand,
)

router = APIRouter(prefix="/brands", tags=["EV Brands"])


@router.get(
    "",
    response_model=list[BrandResponse],
    status_code=status.HTTP_200_OK,
    summary="List active EV brands",
)
async def list_public_brands(db: DbSession) -> list[BrandResponse]:
    """List all active EV brands (public)."""
    brands = await get_all_brands(db, active_only=True)
    return [BrandResponse.model_validate(b) for b in brands]


@router.get(
    "/{brand_id}",
    response_model=BrandResponse,
    status_code=status.HTTP_200_OK,
    summary="Get EV brand details",
)
async def get_brand(brand_id: uuid.UUID, db: DbSession) -> BrandResponse:
    """Retrieve a single EV brand by ID (public)."""
    brand = await get_brand_or_404(db, brand_id)
    return BrandResponse.model_validate(brand)


@router.post(
    "",
    response_model=BrandResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create EV brand (Admin)",
)
async def create_ev_brand(
    payload: BrandCreate,
    admin: AdminUser,
    db: DbSession,
) -> BrandResponse:
    """Create a new EV brand (Admin only)."""
    brand = await create_brand(db, payload, actor_id=admin.id)
    return BrandResponse.model_validate(brand)


@router.patch(
    "/{brand_id}",
    response_model=BrandResponse,
    status_code=status.HTTP_200_OK,
    summary="Update EV brand (Admin)",
)
async def update_ev_brand(
    brand_id: uuid.UUID,
    payload: BrandUpdate,
    admin: AdminUser,
    db: DbSession,
) -> BrandResponse:
    """Update an EV brand (Admin only)."""
    brand = await update_brand(db, brand_id, payload, actor_id=admin.id)
    return BrandResponse.model_validate(brand)


@router.delete(
    "/{brand_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete EV brand (Admin)",
)
async def delete_ev_brand(
    brand_id: uuid.UUID,
    admin: AdminUser,
    db: DbSession,
) -> MessageResponse:
    """Delete an EV brand if no dependent vehicles exist (Admin only)."""
    await delete_brand(db, brand_id, actor_id=admin.id)
    return MessageResponse(message="EV brand deleted successfully.")
