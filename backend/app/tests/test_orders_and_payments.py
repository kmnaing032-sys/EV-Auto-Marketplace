import hashlib
import hmac
import json

from httpx import AsyncClient

from app.core.config import settings


async def test_cart_checkout_payment_and_double_sale_prevention(
    client: AsyncClient,
    admin_headers: dict[str, str],
    customer_headers: dict[str, str],
) -> None:
    b = (
        await client.post(
            "/api/v1/brands", json={"name": "Rivian"}, headers=admin_headers
        )
    ).json()
    c = (
        await client.post(
            "/api/v1/cars",
            json={
                "brand_id": b["id"],
                "model_name": "R1T",
                "manufacturing_year": 2026,
                "price": 73000,
                "battery_capacity": 135,
                "driving_range": 520,
                "motor_power": 600,
                "body_type": "TRUCK",
                "color": "Blue",
                "stock_quantity": 1,
            },
            headers=admin_headers,
        )
    ).json()
    car_id = c["id"]

    add = await client.post(
        "/api/v1/cart/items",
        json={"car_id": car_id, "quantity": 1},
        headers=customer_headers,
    )
    assert add.status_code == 201

    chk = await client.post(
        "/api/v1/orders/checkout",
        json={"shipping_address": "100 EV Rd", "contact_phone": "+1000000002"},
        headers=customer_headers,
    )
    assert chk.status_code == 201
    order_id = chk.json()["id"]

    # Double-sale prevention: vehicle is now RESERVED, cannot be added again
    add_again = await client.post(
        "/api/v1/cart/items",
        json={"car_id": car_id, "quantity": 1},
        headers=customer_headers,
    )
    assert add_again.status_code == 400

    init = await client.post(
        "/api/v1/payments/initiate",
        json={"order_id": order_id, "payment_method": "CARD", "provider": "sandbox"},
        headers=customer_headers,
    )
    assert init.status_code == 201
    tx_id = init.json()["transaction_id"]

    body = json.dumps(
        {
            "transaction_id": tx_id,
            "status": "SUCCEEDED",
            "amount": "73000.00",
            "currency": "USD",
        }
    ).encode("utf-8")
    sig = hmac.new(
        settings.JWT_SECRET_KEY.encode("utf-8"), body, hashlib.sha256
    ).hexdigest()

    hook = await client.post(
        "/api/v1/payments/webhook/sandbox",
        content=body,
        headers={"X-Signature": sig},
    )
    assert hook.status_code == 200
    assert hook.json()["payment_status"] == "SUCCEEDED"

    # Idempotent duplicate webhook
    dup_hook = await client.post(
        "/api/v1/payments/webhook/sandbox",
        content=body,
        headers={"X-Signature": sig},
    )
    assert dup_hook.status_code == 200
    assert dup_hook.json()["payment_status"] == "SUCCEEDED"
