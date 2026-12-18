import io
import uuid
from unittest.mock import AsyncMock, patch

from httpx import AsyncClient
from PIL import Image

from app.core.exceptions import AppException


def _make_png_bytes(width: int = 10, height: int = 10) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color=(37, 99, 235))
    img.save(buf, format="PNG")
    return buf.getvalue()


async def _create_demo_car(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> str:
    b = await client.post(
        "/api/v1/brands",
        json={"name": f"TestBrand-{uuid.uuid4().hex[:6]}"},
        headers=admin_headers,
    )
    brand_id = b.json()["id"]
    c = await client.post(
        "/api/v1/cars",
        json={
            "brand_id": brand_id,
            "model_name": "Model S",
            "manufacturing_year": 2026,
            "price": 75000,
            "battery_capacity": 100,
            "driving_range": 600,
            "motor_power": 500,
            "body_type": "SEDAN",
            "color": "White",
            "stock_quantity": 1,
        },
        headers=admin_headers,
    )
    return c.json()["id"]


async def test_admin_can_upload_valid_image_and_becomes_primary(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> None:
    car_id = await _create_demo_car(client, admin_headers)
    png_bytes = _make_png_bytes()
    mock_url = "https://res.cloudinary.com/demo/image/upload/v1/ev-marketplace/vehicles/car.png"

    with patch(
        "app.services.cloudinary_service.upload_vehicle_image",
        new=AsyncMock(
            return_value={
                "secure_url": mock_url,
                "public_id": "ev-marketplace/vehicles/car_123",
            }
        ),
    ):
        res = await client.post(
            f"/api/v1/cars/{car_id}/images/upload",
            files={"image": ("ev.png", png_bytes, "image/png")},
            headers=admin_headers,
        )

    assert res.status_code == 201
    data = res.json()
    assert data["image_url"] == mock_url
    assert data["is_primary"] is True
    assert data["car_id"] == car_id


async def test_customer_cannot_upload_image(
    client: AsyncClient,
    admin_headers: dict[str, str],
    customer_headers: dict[str, str],
) -> None:
    car_id = await _create_demo_car(client, admin_headers)
    res = await client.post(
        f"/api/v1/cars/{car_id}/images/upload",
        files={"image": ("ev.png", _make_png_bytes(), "image/png")},
        headers=customer_headers,
    )
    assert res.status_code == 403


async def test_unauthenticated_upload_rejected(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> None:
    car_id = await _create_demo_car(client, admin_headers)
    res = await client.post(
        f"/api/v1/cars/{car_id}/images/upload",
        files={"image": ("ev.png", _make_png_bytes(), "image/png")},
    )
    assert res.status_code == 401


async def test_invalid_file_type_rejected(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> None:
    car_id = await _create_demo_car(client, admin_headers)
    res = await client.post(
        f"/api/v1/cars/{car_id}/images/upload",
        files={"image": ("malware.exe", b"MZ...", "application/octet-stream")},
        headers=admin_headers,
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "INVALID_IMAGE_TYPE"


async def test_oversized_image_rejected(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> None:
    car_id = await _create_demo_car(client, admin_headers)
    oversized = b"0" * (5 * 1024 * 1024 + 1)
    res = await client.post(
        f"/api/v1/cars/{car_id}/images/upload",
        files={"image": ("big.png", oversized, "image/png")},
        headers=admin_headers,
    )
    assert res.status_code == 413
    assert res.json()["error"]["code"] == "IMAGE_TOO_LARGE"


async def test_nonexistent_vehicle_returns_404(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> None:
    fake_id = uuid.uuid4()
    res = await client.post(
        f"/api/v1/cars/{fake_id}/images/upload",
        files={"image": ("ev.png", _make_png_bytes(), "image/png")},
        headers=admin_headers,
    )
    assert res.status_code == 404


async def test_cloudinary_upload_failure_handled(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> None:
    car_id = await _create_demo_car(client, admin_headers)
    with patch(
        "app.services.cloudinary_service.upload_vehicle_image",
        new=AsyncMock(
            side_effect=AppException(
                message="Failed to upload image to cloud storage.",
                status_code=502,
                error_code="CLOUDINARY_UPLOAD_FAILED",
            )
        ),
    ):
        res = await client.post(
            f"/api/v1/cars/{car_id}/images/upload",
            files={"image": ("ev.png", _make_png_bytes(), "image/png")},
            headers=admin_headers,
        )
    assert res.status_code == 502
    assert res.json()["error"]["code"] == "CLOUDINARY_UPLOAD_FAILED"
