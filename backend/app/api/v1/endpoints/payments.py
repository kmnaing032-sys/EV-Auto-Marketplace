import uuid

from fastapi import APIRouter, Header, Request, status

from app.database.dependencies import DbSession
from app.schemas.payment import (
    PaymentInitiateRequest,
    PaymentInitiateResponse,
    PaymentResponse,
    RefundRequest,
)
from app.services.auth.dependencies import AdminUser, CustomerUser
from app.services.payments.payment_service import (
    handle_payment_webhook,
    initiate_payment,
    list_customer_payments,
    refund_payment_admin,
)

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post(
    "/initiate",
    response_model=PaymentInitiateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Initiate online payment for an order",
)
async def initiate_order_payment(
    payload: PaymentInitiateRequest,
    customer: CustomerUser,
    db: DbSession,
) -> PaymentInitiateResponse:
    """Create a payment transaction and provider checkout session."""
    payment, checkout_url = await initiate_payment(
        db,
        user_id=customer.id,
        order_id=payload.order_id,
        payment_method=payload.payment_method,
        provider_name=payload.provider,
    )
    return PaymentInitiateResponse(
        payment_id=payment.id,
        order_id=payment.order_id,
        provider=payment.provider,
        transaction_id=payment.transaction_id or "",
        checkout_url=checkout_url,
        amount=payment.amount,
        currency=payment.currency,
        status=payment.payment_status,
    )


@router.post(
    "/webhook/{provider}",
    response_model=PaymentResponse,
    status_code=status.HTTP_200_OK,
    summary="Payment provider webhook",
)
async def payment_webhook(
    provider: str,
    request: Request,
    db: DbSession,
    x_signature: str = Header(default="", alias="X-Signature"),
) -> PaymentResponse:
    """Handle server-to-server payment webhook with signature verification and idempotency."""
    raw_body = await request.body()
    payment = await handle_payment_webhook(
        db,
        provider_name=provider,
        raw_body=raw_body,
        signature=x_signature,
    )
    return PaymentResponse.model_validate(payment)


@router.get(
    "/my",
    response_model=list[PaymentResponse],
    status_code=status.HTTP_200_OK,
    summary="View customer payment history",
)
async def my_payments(
    customer: CustomerUser,
    db: DbSession,
) -> list[PaymentResponse]:
    """Return payment history for the authenticated customer."""
    payments = await list_customer_payments(db, customer.id)
    return [PaymentResponse.model_validate(p) for p in payments]


@router.post(
    "/{payment_id}/refund",
    response_model=PaymentResponse,
    status_code=status.HTTP_200_OK,
    summary="Refund a succeeded payment (Admin)",
)
async def refund_payment(
    payment_id: uuid.UUID,
    payload: RefundRequest,
    admin: AdminUser,
    db: DbSession,
) -> PaymentResponse:
    """Issue a refund for a succeeded payment (Admin only)."""
    payment = await refund_payment_admin(
        db,
        payment_id=payment_id,
        actor_id=admin.id,
        reason=payload.reason,
    )
    return PaymentResponse.model_validate(payment)
