import uuid
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_refresh_token, decode_token
from app.models.refresh_token import RefreshToken


async def store_refresh_token(
    db: AsyncSession,
    user_id: uuid.UUID,
    jti: str,
    expires_at: datetime,
) -> RefreshToken:
    """Persist a newly issued refresh token JTI in the database."""
    record = RefreshToken(
        user_id=user_id,
        token_jti=jti,
        is_revoked=False,
        expires_at=expires_at,
    )
    db.add(record)
    await db.flush()
    return record


async def revoke_refresh_token(db: AsyncSession, jti: str) -> None:
    """Revoke a single refresh token by its JTI."""
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.token_jti == jti)
        .values(is_revoked=True)
    )


async def revoke_all_user_tokens(db: AsyncSession, user_id: uuid.UUID) -> None:
    """Revoke all active refresh tokens for a user (e.g. password reset/logout all)."""
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.is_revoked.is_(False))
        .values(is_revoked=True)
    )


async def rotate_refresh_token(
    db: AsyncSession,
    raw_refresh_token: str,
) -> tuple[uuid.UUID, str, str, datetime] | None:
    """
    Validate a refresh token, revoke it, and issue a new rotated refresh token.
    Returns (user_id, new_token, new_jti, new_expires_at) or None if invalid/revoked.
    """
    payload = decode_token(raw_refresh_token)
    if not payload or payload.get("type") != "refresh":
        return None

    jti = payload.get("jti")
    sub = payload.get("sub")
    if not jti or not sub:
        return None

    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_jti == jti)
    )
    token_record = result.scalar_one_or_none()
    if token_record is None or token_record.is_revoked:
        return None

    expires_at = token_record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        return None

    # Revoke old token and issue new rotated token
    token_record.is_revoked = True
    new_token, new_jti, new_expires_at = create_refresh_token(subject=sub)
    await store_refresh_token(db, token_record.user_id, new_jti, new_expires_at)
    return token_record.user_id, new_token, new_jti, new_expires_at
