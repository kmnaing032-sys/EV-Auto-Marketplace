import hashlib
import hmac
import json
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from app.core.config import settings


@dataclass
class CheckoutSessionResult:
    transaction_id: str
    checkout_url: str


@dataclass
class VerificationResult:
    is_paid: bool
    status: str  # SUCCEEDED | FAILED | CANCELLED | PENDING
    amount: Decimal
    currency: str


class PaymentProvider(ABC):
    """Abstract payment provider interface."""

    @abstractmethod
    async def create_checkout_session(
        self,
        *,
        order_id: uuid.UUID,
        amount: Decimal,
        currency: str,
    ) -> CheckoutSessionResult:
        """Create a checkout session with the payment provider."""

    @abstractmethod
    def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """Verify cryptographic webhook signature."""

    @abstractmethod
    async def verify_transaction(self, transaction_id: str) -> VerificationResult:
        """Verify transaction status server-to-server."""

    @abstractmethod
    async def refund_transaction(self, transaction_id: str, amount: Decimal) -> bool:
        """Issue a refund for a settled transaction."""


class SandboxPaymentProvider(PaymentProvider):
    """Development/test sandbox payment provider adapter."""

    def __init__(self, secret: str) -> None:
        self.secret = secret

    async def create_checkout_session(
        self,
        *,
        order_id: uuid.UUID,
        amount: Decimal,
        currency: str,
    ) -> CheckoutSessionResult:
        tx_id = f"sbx_{uuid.uuid4().hex[:16]}"
        return CheckoutSessionResult(
            transaction_id=tx_id,
            checkout_url=f"https://sandbox.pay.local/checkout/{tx_id}",
        )

    def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        expected = hmac.new(
            self.secret.encode("utf-8"),
            payload,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    async def verify_transaction(self, transaction_id: str) -> VerificationResult:
        return VerificationResult(
            is_paid=True,
            status="SUCCEEDED",
            amount=Decimal("0.00"),
            currency="USD",
        )

    async def refund_transaction(self, transaction_id: str, amount: Decimal) -> bool:
        return True


def get_payment_provider(provider_name: str) -> PaymentProvider:
    """Resolve a payment provider adapter by name."""
    if provider_name == "sandbox":
        if settings.ENVIRONMENT == "production":
            raise ValueError("Sandbox payment provider is disabled in production.")
        return SandboxPaymentProvider(secret=settings.JWT_SECRET_KEY)
    raise ValueError(f"Unsupported payment provider: {provider_name}")
