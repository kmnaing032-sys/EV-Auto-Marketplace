from fastapi import APIRouter, Depends, status

from app.database.dependencies import DbSession
from app.middleware.rate_limit import login_rate_limiter
from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LogoutRequest,
    MessageResponse,
    RefreshTokenRequest,
    ResetPasswordRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.services.auth.auth_service import (
    authenticate_user,
    change_user_password,
    logout_user,
    refresh_user_tokens,
    register_customer,
    request_password_reset,
    reset_user_password,
    update_user_profile,
)
from app.services.auth.dependencies import CurrentUser

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer account",
)
async def register(payload: UserRegisterRequest, db: DbSession) -> UserResponse:
    """Register a new customer with email/phone uniqueness and strong password validation."""
    user = await register_customer(db, payload)
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(login_rate_limiter)],
    summary="Login with email and password",
)
async def login(payload: UserLoginRequest, db: DbSession) -> TokenResponse:
    """Authenticate user and return JWT access and refresh tokens."""
    user, access_token, refresh_token = await authenticate_user(
        db, payload.email, payload.password
    )
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Rotate refresh token and issue new access token",
)
async def refresh_tokens(
    payload: RefreshTokenRequest,
    db: DbSession,
) -> TokenResponse:
    """Exchange a valid refresh token for a new access and rotated refresh token."""
    user, access_token, refresh_token = await refresh_user_tokens(
        db, payload.refresh_token
    )
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user),
    )


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="View current user profile",
)
async def get_profile(current_user: CurrentUser) -> UserResponse:
    """Return the authenticated user's profile."""
    return UserResponse.model_validate(current_user)


@router.patch(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update current user profile",
)
async def update_profile(
    payload: UpdateProfileRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> UserResponse:
    """Update the authenticated user's full_name or phone."""
    user = await update_user_profile(
        db,
        current_user,
        full_name=payload.full_name,
        phone=payload.phone,
    )
    return UserResponse.model_validate(user)


@router.post(
    "/change-password",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Change password",
)
async def change_password(
    payload: ChangePasswordRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MessageResponse:
    """Change password for the authenticated user and revoke all refresh tokens."""
    await change_user_password(
        db,
        current_user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )
    return MessageResponse(message="Password updated successfully.")


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Request password reset",
)
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: DbSession,
) -> MessageResponse:
    """Initiate password reset without revealing whether the email exists."""
    await request_password_reset(db, payload.email)
    return MessageResponse(
        message="If an account with that email exists, a password reset link has been sent."
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Reset password with token",
)
async def reset_password(
    payload: ResetPasswordRequest,
    db: DbSession,
) -> MessageResponse:
    """Reset password using a valid reset token and revoke all refresh tokens."""
    await reset_user_password(
        db,
        token=payload.token,
        new_password=payload.new_password,
    )
    return MessageResponse(message="Password has been reset successfully.")


@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout and revoke refresh token",
)
async def logout(
    payload: LogoutRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MessageResponse:
    """Revoke the provided refresh token."""
    await logout_user(db, payload.refresh_token)
    return MessageResponse(message="Logged out successfully.")
