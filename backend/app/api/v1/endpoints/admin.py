import uuid

from fastapi import APIRouter, Query, Response, status

from app.database.dependencies import DbSession
from app.schemas.admin import (
    AuditLogResponse,
    DashboardSummaryResponse,
    InventoryResponse,
    InventoryUpdateRequest,
    UserStatusUpdateRequest,
)
from app.schemas.auth import UserResponse
from app.services.admin_service import (
    generate_sales_csv,
    get_dashboard_summary,
    list_audit_logs_admin,
    list_customers_admin,
    list_inventories_admin,
    set_user_active_status,
    update_inventory_stock,
)
from app.services.auth.dependencies import AdminUser

router = APIRouter(prefix="/admin", tags=["Admin Management"])


@router.get("/dashboard", response_model=DashboardSummaryResponse)
async def dashboard(admin: AdminUser, db: DbSession) -> DashboardSummaryResponse:
    """Return high-level marketplace metrics (Admin only)."""
    return await get_dashboard_summary(db)


@router.get("/users", response_model=list[UserResponse])
async def list_customers(
    admin: AdminUser,
    db: DbSession,
    q: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[UserResponse]:
    """List and search customer accounts (Admin only)."""
    users = await list_customers_admin(db, q=q, limit=limit, offset=offset)
    return [UserResponse.model_validate(u) for u in users]


@router.patch("/users/{user_id}/status", response_model=UserResponse)
async def update_user_status(
    user_id: uuid.UUID,
    payload: UserStatusUpdateRequest,
    admin: AdminUser,
    db: DbSession,
) -> UserResponse:
    """Activate or deactivate a user account (Admin only)."""
    user = await set_user_active_status(
        db, target_user_id=user_id, is_active=payload.is_active, actor_id=admin.id
    )
    return UserResponse.model_validate(user)


@router.get("/inventory", response_model=list[InventoryResponse])
async def list_inventory(admin: AdminUser, db: DbSession) -> list[InventoryResponse]:
    """List all vehicle inventories (Admin only)."""
    return [InventoryResponse.model_validate(i) for i in await list_inventories_admin(db)]


@router.patch("/inventory/{car_id}", response_model=InventoryResponse)
async def update_inventory(
    car_id: uuid.UUID,
    payload: InventoryUpdateRequest,
    admin: AdminUser,
    db: DbSession,
) -> InventoryResponse:
    """Update vehicle stock quantity (Admin only)."""
    inv = await update_inventory_stock(
        db, car_id=car_id, stock_quantity=payload.stock_quantity, actor_id=admin.id
    )
    return InventoryResponse.model_validate(inv)


@router.get("/reports/sales/csv", status_code=status.HTTP_200_OK)
async def export_sales_csv(admin: AdminUser, db: DbSession) -> Response:
    """Export orders/sales report as CSV (Admin only)."""
    csv_data = await generate_sales_csv(db)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sales_report.csv"},
    )


@router.get("/audit-logs", response_model=list[AuditLogResponse])
async def get_audit_logs(
    admin: AdminUser,
    db: DbSession,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[AuditLogResponse]:
    """View immutable audit logs (Admin only)."""
    logs = await list_audit_logs_admin(db, limit=limit, offset=offset)
    return [AuditLogResponse.model_validate(log) for log in logs]
