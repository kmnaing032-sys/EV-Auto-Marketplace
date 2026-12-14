import os
from collections.abc import AsyncGenerator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault(
    "JWT_SECRET_KEY",
    "test_secret_key_for_pytest_at_least_32_characters_long",
)
os.environ.setdefault("ENVIRONMENT", "test")

from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.dependencies import get_db
from app.main import app as fastapi_app
import app.models  # noqa: F401
from app.models.user import User, UserRole


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False
    )
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    fastapi_app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
    fastapi_app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def admin_headers(db_session: AsyncSession) -> dict[str, str]:
    admin = User(
        full_name="Test Admin",
        email="admin@test.ev",
        phone="+1000000001",
        hashed_password=hash_password("AdminPass1!"),
        role=UserRole.ADMIN,
        is_active=True,
        is_verified=True,
    )
    db_session.add(admin)
    await db_session.commit()
    await db_session.refresh(admin)
    token = create_access_token(str(admin.id), UserRole.ADMIN.value)
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def customer_headers(db_session: AsyncSession) -> dict[str, str]:
    customer = User(
        full_name="Test Customer",
        email="customer@test.ev",
        phone="+1000000002",
        hashed_password=hash_password("CustomerPass1!"),
        role=UserRole.CUSTOMER,
        is_active=True,
        is_verified=True,
    )
    db_session.add(customer)
    await db_session.commit()
    await db_session.refresh(customer)
    token = create_access_token(str(customer.id), UserRole.CUSTOMER.value)
    return {"Authorization": f"Bearer {token}"}
