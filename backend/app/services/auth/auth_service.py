from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.core.security import hash_password
from app.crud.user import create_user, get_user_by_email, get_user_by_phone
from app.models.user import User, UserRole
from app.schemas.auth import UserRegisterRequest


async def register_customer(
    db: AsyncSession,
    payload: UserRegisterRequest,
) -> User:
    """Register a new customer account after verifying email and phone uniqueness."""
    if await get_user_by_email(db, payload.email):
        raise AppException(
            message="An account with this email already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="EMAIL_ALREADY_EXISTS",
        )

    if await get_user_by_phone(db, payload.phone):
        raise AppException(
            message="An account with this phone number already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="PHONE_ALREADY_EXISTS",
        )

    user = await create_user(
        db,
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        hashed_password=hash_password(payload.password),
        role=UserRole.CUSTOMER,
    )
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(
    db: AsyncSession,
    email: str,
    password: str,
) -> tuple[User, str, str]:
    """Authenticate user by email/password and issue access + refresh tokens."""
    from app.core.security import (
        create_access_token,
        create_refresh_token,
        verify_password,
    )
    from app.services.auth.token_service import store_refresh_token

    user = await get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        raise AppException(
            message="Invalid email or password.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_CREDENTIALS",
        )

    if not user.is_active:
        raise AppException(
            message="Account is deactivated. Please contact support.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ACCOUNT_INACTIVE",
        )

    access_token = create_access_token(
        subject=str(user.id),
        role=user.role.value,
    )
    refresh_token, jti, expires_at = create_refresh_token(subject=str(user.id))
    await store_refresh_token(db, user.id, jti, expires_at)
    await db.commit()
    return user, access_token, refresh_token


async def refresh_user_tokens(
    db: AsyncSession,
    raw_refresh_token: str,
) -> tuple[User, str, str]:
    """Rotate refresh token and issue a new access + refresh token pair."""
    from app.core.security import create_access_token
    from app.crud.user import get_user_by_id
    from app.services.auth.token_service import rotate_refresh_token

    rotated = await rotate_refresh_token(db, raw_refresh_token)
    if not rotated:
        raise AppException(
            message="Invalid or expired refresh token.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_REFRESH_TOKEN",
        )

    user_id, new_refresh_token, _, _ = rotated
    user = await get_user_by_id(db, user_id)
    if not user or not user.is_active:
        raise AppException(
            message="User account is unavailable.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_REFRESH_TOKEN",
        )

    new_access_token = create_access_token(
        subject=str(user.id),
        role=user.role.value,
    )
    await db.commit()
    return user, new_access_token, new_refresh_token


async def update_user_profile(
    db: AsyncSession,
    user: User,
    *,
    full_name: str | None = None,
    phone: str | None = None,
) -> User:
    """Update authenticated user's profile fields."""
    if phone is not None and phone != user.phone:
        existing = await get_user_by_phone(db, phone)
        if existing and existing.id != user.id:
            raise AppException(
                message="An account with this phone number already exists.",
                status_code=status.HTTP_409_CONFLICT,
                error_code="PHONE_ALREADY_EXISTS",
            )
        user.phone = phone

    if full_name is not None:
        user.full_name = full_name

    await db.commit()
    await db.refresh(user)
    return user


async def change_user_password(
    db: AsyncSession,
    user: User,
    *,
    current_password: str,
    new_password: str,
) -> None:
    """Verify current password, update to new password, and revoke all refresh tokens."""
    from app.core.security import verify_password
    from app.services.auth.token_service import revoke_all_user_tokens

    if not verify_password(current_password, user.hashed_password):
        raise AppException(
            message="Current password is incorrect.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_CURRENT_PASSWORD",
        )

    user.hashed_password = hash_password(new_password)
    await revoke_all_user_tokens(db, user.id)
    await db.commit()


async def request_password_reset(db: AsyncSession, email: str) -> str | None:
    """Generate a password reset token if the user exists (never reveals existence)."""
    from app.core.logging import logger
    from app.core.security import create_password_reset_token

    user = await get_user_by_email(db, email)
    if not user or not user.is_active:
        return None

    token = create_password_reset_token(user.email)
    logger.info("Password reset requested for user_id=%s", user.id)
    return token


async def reset_user_password(
    db: AsyncSession,
    *,
    token: str,
    new_password: str,
) -> None:
    """Validate reset token, update password, and revoke all refresh tokens."""
    from app.core.security import verify_password_reset_token
    from app.services.auth.token_service import revoke_all_user_tokens

    email = verify_password_reset_token(token)
    if not email:
        raise AppException(
            message="Invalid or expired password reset token.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_RESET_TOKEN",
        )

    user = await get_user_by_email(db, email)
    if not user or not user.is_active:
        raise AppException(
            message="Invalid or expired password reset token.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_RESET_TOKEN",
        )

    user.hashed_password = hash_password(new_password)
    await revoke_all_user_tokens(db, user.id)
    await db.commit()


async def logout_user(db: AsyncSession, raw_refresh_token: str) -> None:
    """Revoke the provided refresh token on logout."""
    from app.core.security import decode_token
    from app.services.auth.token_service import revoke_refresh_token

    payload = decode_token(raw_refresh_token)
    if payload and payload.get("type") == "refresh" and payload.get("jti"):
        await revoke_refresh_token(db, str(payload["jti"]))
        await db.commit()
