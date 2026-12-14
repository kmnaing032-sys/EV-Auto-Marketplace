import json
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppException
from app.models.inventory import Inventory
from app.models.order import Order, OrderStatus, OrderStatusHistory
from app.models.payment import Payment, PaymentStatus
from app.services.audit_service import record_audit_log
from app.services.inventory.inventory_service import sync_car_availability_status
from app.services.payments.provider import get_payment_provider


async def initiate_payment(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    order_id: uuid.UUID,
    payment_method: str,
    provider_name: str,
) -> tuple[Payment, str]:
    """Initiate a payment transaction and generate a provider checkout session."""
    res = await db.execute(select(Order).where(Order.id == order_id))
    order = res.scalar_one_or_none()
    if not order or order.user_id != user_id:
        raise AppException(
            message="Order not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="ORDER_NOT_FOUND",
        )

    if order.status not in {OrderStatus.RESERVED, OrderStatus.AWAITING_PAYMENT}:
        raise AppException(
            message=f"Order in status {order.status.value} cannot be paid.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="ORDER_NOT_PAYABLE",
        )

    try:
        provider = get_payment_provider(provider_name)
    except ValueError as exc:
        raise AppException(
            message=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="UNSUPPORTED_PROVIDER",
        )

    session = await provider.create_checkout_session(
        order_id=order.id,
        amount=order.total_amount,
        currency=order.currency,
    )

    payment = Payment(
        order_id=order.id,
        payment_method=payment_method,
        provider=provider_name,
        transaction_id=session.transaction_id,
        amount=order.total_amount,
        currency=order.currency,
        payment_status=PaymentStatus.PENDING,
    )
    db.add(payment)

    if order.status == OrderStatus.RESERVED:
        order.status = OrderStatus.AWAITING_PAYMENT
        db.add(
            OrderStatusHistory(
                order_id=order.id,
                from_status=OrderStatus.RESERVED,
                to_status=OrderStatus.AWAITING_PAYMENT,
                changed_by=user_id,
                reason="Payment initiated",
            )
        )

    await db.commit()
    await db.refresh(payment)
    return payment, session.checkout_url


async def _finalize_successful_payment(
    db: AsyncSession,
    payment: Payment,
    order: Order,
) -> None:
    """Mark payment succeeded, order paid, and convert reserved inventory to sold."""
    payment.payment_status = PaymentStatus.SUCCEEDED
    payment.verified_at = datetime.now(timezone.utc)

    old_status = order.status
    order.status = OrderStatus.PAID
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=old_status,
            to_status=OrderStatus.PAID,
            changed_by=None,
            reason=f"Payment verified ({payment.provider}:{payment.transaction_id})",
        )
    )

    for item in order.items:
        inv_res = await db.execute(
            select(Inventory)
            .where(Inventory.car_id == item.car_id)
            .with_for_update()
        )
        inv = inv_res.scalar_one_or_none()
        if inv:
            inv.reserved_quantity = max(0, inv.reserved_quantity - item.quantity)
            inv.sold_quantity += item.quantity
            await sync_car_availability_status(db, item.car_id)


async def handle_payment_webhook(
    db: AsyncSession,
    *,
    provider_name: str,
    raw_body: bytes,
    signature: str,
) -> Payment:
    """Verify webhook signature, validate amount/currency, and process idempotently."""
    try:
        provider = get_payment_provider(provider_name)
    except ValueError as exc:
        raise AppException(
            message=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="UNSUPPORTED_PROVIDER",
        )

    if not provider.verify_webhook_signature(raw_body, signature):
        raise AppException(
            message="Invalid webhook signature.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_WEBHOOK_SIGNATURE",
        )

    data = json.loads(raw_body.decode("utf-8"))
    tx_id = data.get("transaction_id")
    event_status = data.get("status")
    amount = Decimal(str(data.get("amount", "0")))
    currency = str(data.get("currency", ""))

    res = await db.execute(
        select(Payment).where(
            Payment.provider == provider_name,
            Payment.transaction_id == tx_id,
        )
    )
    payment = res.scalar_one_or_none()
    if not payment:
        raise AppException(
            message="Payment transaction not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="PAYMENT_NOT_FOUND",
        )

    # Idempotency: if already finalized, return without reprocessing
    if payment.payment_status in {
        PaymentStatus.SUCCEEDED,
        PaymentStatus.FAILED,
        PaymentStatus.CANCELLED,
        PaymentStatus.REFUNDED,
    }:
        return payment

    if amount != payment.amount or currency != payment.currency:
        raise AppException(
            message="Payment amount or currency mismatch.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="PAYMENT_MISMATCH",
        )

    order_res = await db.execute(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == payment.order_id)
    )
    order = order_res.scalar_one()

    if event_status == "SUCCEEDED":
        await _finalize_successful_payment(db, payment, order)
    elif event_status == "FAILED":
        payment.payment_status = PaymentStatus.FAILED
    elif event_status == "CANCELLED":
        payment.payment_status = PaymentStatus.CANCELLED

    await db.commit()
    await db.refresh(payment)
    return payment


async def refund_payment_admin(
    db: AsyncSession,
    *,
    payment_id: uuid.UUID,
    actor_id: uuid.UUID,
    reason: str | None = None,
) -> Payment:
    """Refund a succeeded payment (Admin only)."""
    res = await db.execute(select(Payment).where(Payment.id == payment_id))
    payment = res.scalar_one_or_none()
    if not payment:
        raise AppException(
            message="Payment not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="PAYMENT_NOT_FOUND",
        )

    if payment.payment_status != PaymentStatus.SUCCEEDED:
        raise AppException(
            message="Only succeeded payments can be refunded.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="PAYMENT_NOT_REFUNDABLE",
        )

    provider = get_payment_provider(payment.provider)
    ok = await provider.refund_transaction(
        payment.transaction_id or "", payment.amount
    )
    if not ok:
        raise AppException(
            message="Provider refund failed.",
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="REFUND_FAILED",
        )

    payment.payment_status = PaymentStatus.REFUNDED
    order_res = await db.execute(select(Order).where(Order.id == payment.order_id))
    order = order_res.scalar_one()
    old_status = order.status
    order.status = OrderStatus.REFUNDED
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=old_status,
            to_status=OrderStatus.REFUNDED,
            changed_by=actor_id,
            reason=reason or "Refunded by admin",
        )
    )
    await record_audit_log(
        db,
        actor_id=actor_id,
        action="REFUND_PAYMENT",
        entity_type="Payment",
        entity_id=str(payment.id),
        details=f"Refunded {payment.amount} {payment.currency}",
    )
    await db.commit()
    await db.refresh(payment)
    return payment


async def list_customer_payments(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> list[Payment]:
    """List payment history for a customer."""
    res = await db.execute(
        select(Payment)
        .join(Order, Payment.order_id == Order.id)
        .where(Order.user_id == user_id)
        .order_by(Payment.created_at.desc())
    )
    return list(res.scalars().all())
