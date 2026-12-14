from httpx import AsyncClient


async def test_health_and_readiness(client: AsyncClient) -> None:
    r1 = await client.get("/health")
    r2 = await client.get("/api/v1/health")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r2.json()["status"] == "healthy"


async def test_register_login_refresh_and_profile(client: AsyncClient) -> None:
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "user@test.ev",
            "phone": "+1555111222",
            "password": "StrongPassword1!",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["role"] == "CUSTOMER"

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "user@test.ev", "password": "StrongPassword1!"},
    )
    assert login.status_code == 200
    tokens = login.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    me = await client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "user@test.ev"

    ref = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert ref.status_code == 200

    # Reuse of rotated refresh token must fail
    reuse = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert reuse.status_code == 401


async def test_rbac_blocks_customer_from_admin_routes(
    client: AsyncClient,
    customer_headers: dict[str, str],
) -> None:
    r = await client.get("/api/v1/admin/dashboard", headers=customer_headers)
    assert r.status_code == 403
