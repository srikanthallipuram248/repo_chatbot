"""
Authentication Router
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from src.common.responses import ApiResponse
from src.core.database import get_db

from src.modules.authentication.dependencies import get_current_active_user
from src.modules.authentication.schemas.auth_request import (
    LoginRequest,
    RefreshTokenRequest,
)
from src.modules.authentication.schemas.auth_response import TokenResponse
from src.modules.authentication.services.auth_service import AuthService

from src.modules.users.models.user_model import User
from src.modules.users.schemas.user_request import CreateUserRequest
from src.modules.users.schemas.user_response import UserResponse
from src.modules.users.services.user_service import UserService


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


# ==========================================================
# Register
# ==========================================================

@router.post(
    "/register",
    response_model=ApiResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
)
def register(
    request: CreateUserRequest,
    db: Session = Depends(get_db),
):
    service = UserService(db)

    user = service.create_user(request)

    return ApiResponse(
        message="User registered successfully.",
        data=user,
    )


# ==========================================================
# Login
# ==========================================================

@router.post(
    "/login",
    response_model=ApiResponse[TokenResponse],
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    service = AuthService(db)

    tokens = service.login(
        request.email,
        request.password,
    )

    return ApiResponse(
        message="Login successful.",
        data=tokens,
    )


# ==========================================================
# Refresh Token
# ==========================================================

@router.post(
    "/refresh",
    response_model=ApiResponse[TokenResponse],
)
def refresh(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    service = AuthService(db)

    tokens = service.refresh_token(
        request.refresh_token,
    )

    return ApiResponse(
        message="Access token refreshed.",
        data=tokens,
    )


# ==========================================================
# Logout
# ==========================================================

@router.post(
    "/logout",
    response_model=ApiResponse,
)
def logout():
    """
    JWT logout is handled client-side.
    Later this can be extended with Redis token blacklisting.
    """
    return ApiResponse(
        message="Logged out successfully.",
    )


# ==========================================================
# Current User
# ==========================================================

@router.get(
    "/me",
    response_model=ApiResponse[UserResponse],
)
def me(
    current_user: User = Depends(get_current_active_user),
):
    return ApiResponse(
        data=UserResponse.model_validate(current_user),
    )