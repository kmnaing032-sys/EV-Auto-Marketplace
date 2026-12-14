import uuid

from fastapi import APIRouter, status

from app.database.dependencies import DbSession
from app.schemas.auth import MessageResponse
from app.schemas.customer import (
    AddressCreate,
    AddressResponse,
    FavoriteResponse,
    NotificationResponse,
    TestDriveCreate,
    TestDriveResponse,
    TestDriveStatusUpdate,
)
from app.services.auth.dependencies import AdminUser, CustomerUser
from app.services.notifications.customer_service import (
    add_favorite,
    create_address,
    create_test_drive,
    delete_address,
    list_addresses,
    list_customer_test_drives,
    list_favorites,
    list_notifications,
    mark_notification_read,
    remove_favorite,
    update_test_drive_status_admin,
)

router = APIRouter(prefix="/customer", tags=["Customer Features"])


@router.get("/addresses", response_model=list[AddressResponse])
async def get_addresses(customer: CustomerUser, db: DbSession) -> list[AddressResponse]:
    return [AddressResponse.model_validate(a) for a in await list_addresses(db, customer.id)]


@router.post("/addresses", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
async def add_address(
    payload: AddressCreate,
    customer: CustomerUser,
    db: DbSession,
) -> AddressResponse:
    return AddressResponse.model_validate(await create_address(db, customer.id, payload))


@router.delete("/addresses/{address_id}", response_model=MessageResponse)
async def remove_address(
    address_id: uuid.UUID,
    customer: CustomerUser,
    db: DbSession,
) -> MessageResponse:
    await delete_address(db, customer.id, address_id)
    return MessageResponse(message="Address deleted successfully.")


@router.get("/favorites", response_model=list[FavoriteResponse])
async def get_favorites(customer: CustomerUser, db: DbSession) -> list[FavoriteResponse]:
    return [FavoriteResponse.model_validate(f) for f in await list_favorites(db, customer.id)]


@router.post("/favorites/{car_id}", response_model=FavoriteResponse, status_code=status.HTTP_201_CREATED)
async def favorite_car(
    car_id: uuid.UUID,
    customer: CustomerUser,
    db: DbSession,
) -> FavoriteResponse:
    return FavoriteResponse.model_validate(await add_favorite(db, customer.id, car_id))


@router.delete("/favorites/{car_id}", response_model=MessageResponse)
async def unfavorite_car(
    car_id: uuid.UUID,
    customer: CustomerUser,
    db: DbSession,
) -> MessageResponse:
    await remove_favorite(db, customer.id, car_id)
    return MessageResponse(message="Removed from favorites.")


@router.post("/test-drives", response_model=TestDriveResponse, status_code=status.HTTP_201_CREATED)
async def book_test_drive(
    payload: TestDriveCreate,
    customer: CustomerUser,
    db: DbSession,
) -> TestDriveResponse:
    return TestDriveResponse.model_validate(await create_test_drive(db, customer.id, payload))


@router.get("/test-drives", response_model=list[TestDriveResponse])
async def my_test_drives(customer: CustomerUser, db: DbSession) -> list[TestDriveResponse]:
    return [
        TestDriveResponse.model_validate(b)
        for b in await list_customer_test_drives(db, customer.id)
    ]


@router.patch("/test-drives/admin/{booking_id}", response_model=TestDriveResponse)
async def admin_update_test_drive(
    booking_id: uuid.UUID,
    payload: TestDriveStatusUpdate,
    admin: AdminUser,
    db: DbSession,
) -> TestDriveResponse:
    return TestDriveResponse.model_validate(
        await update_test_drive_status_admin(db, booking_id, payload.status)
    )


@router.get("/notifications", response_model=list[NotificationResponse])
async def my_notifications(
    customer: CustomerUser,
    db: DbSession,
) -> list[NotificationResponse]:
    return [
        NotificationResponse.model_validate(n)
        for n in await list_notifications(db, customer.id)
    ]


@router.patch("/notifications/{notification_id}/read", response_model=NotificationResponse)
async def read_notification(
    notification_id: uuid.UUID,
    customer: CustomerUser,
    db: DbSession,
) -> NotificationResponse:
    return NotificationResponse.model_validate(
        await mark_notification_read(db, customer.id, notification_id)
    )
