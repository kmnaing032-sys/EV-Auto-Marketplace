from httpx import AsyncClient


async def test_brand_car_and_public_catalog(
    client: AsyncClient,
    admin_headers: dict[str, str],
) -> None:
    b = await client.post(
        "/api/v1/brands",
        json={"name": "Tesla"},
        headers=admin_headers,
    )
    assert b.status_code == 201
    brand_id = b.json()["id"]

    c = await client.post(
        "/api/v1/cars",
        json={
            "brand_id": brand_id,
            "model_name": "Model Y",
            "manufacturing_year": 2026,
            "price": 47990,
            "battery_capacity": 75,
            "driving_range": 533,
            "motor_power": 255,
            "body_type": "SUV",
            "color": "Pearl White",
            "is_featured": True,
            "stock_quantity": 2,
        },
        headers=admin_headers,
    )
    assert c.status_code == 201

    cat = await client.get("/api/v1/catalog/cars?q=Model")
    assert cat.status_code == 200
    assert cat.json()["total"] == 1

    dash = await client.get("/api/v1/admin/dashboard", headers=admin_headers)
    assert dash.status_code == 200
    assert dash.json()["available_vehicles"] == 1

    csv_res = await client.get("/api/v1/admin/reports/sales/csv", headers=admin_headers)
    assert csv_res.status_code == 200
    assert "order_number" in csv_res.text
