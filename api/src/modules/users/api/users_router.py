"""
Users API Router
"""

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Response
from fastapi import status
from sqlalchemy.orm import Session

from src.common.responses import ApiResponse
from src.core.database import get_db

from src.modules.users.schemas.user_request import (
    ChangePasswordRequest,
    CreateUserRequest,
    UpdateUserRequest,
)

from src.modules.users.schemas.user_response import (
    UserListResponse,
    UserResponse,
)

from src.modules.users.services.user_service import UserService


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


# ==========================================================
# Create User
# ==========================================================

@router.post(
    "/",
    response_model=ApiResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    request: CreateUserRequest,
    db: Session = Depends(get_db),
) -> ApiResponse[UserResponse]:

    service = UserService(db)

    user = service.create_user(request)

    return ApiResponse(
        message="User created successfully.",
        data=user,
    )


# ==========================================================
# Get User
# ==========================================================

@router.get(
    "/{user_id}",
    response_model=ApiResponse[UserResponse],
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
) -> ApiResponse[UserResponse]:

    service = UserService(db)

    user = service.get_user(user_id)

    return ApiResponse(
        data=user,
    )


# ==========================================================
# Get All Users
# ==========================================================

@router.get(
    "/",
    response_model=ApiResponse[UserListResponse],
)
def get_users(
    db: Session = Depends(get_db),
) -> ApiResponse[UserListResponse]:

    service = UserService(db)

    users = service.get_users()

    return ApiResponse(
        data=users,
    )


# ==========================================================
# Update User
# ==========================================================

@router.put(
    "/{user_id}",
    response_model=ApiResponse[UserResponse],
)
def update_user(
    user_id: int,
    request: UpdateUserRequest,
    db: Session = Depends(get_db),
) -> ApiResponse[UserResponse]:

    service = UserService(db)

    user = service.update_user(
        user_id=user_id,
        request=request,
    )

    return ApiResponse(
        message="User updated successfully.",
        data=user,
    )


# ==========================================================
# Change Password
# ==========================================================

@router.patch(
    "/{user_id}/password",
    response_model=ApiResponse,
)
def change_password(
    user_id: int,
    request: ChangePasswordRequest,
    db: Session = Depends(get_db),
) -> ApiResponse:

    service = UserService(db)

    service.change_password(
        user_id=user_id,
        request=request,
    )

    return ApiResponse(
        message="Password updated successfully.",
    )


# ==========================================================
# Delete User
# ==========================================================

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
) -> Response:

    service = UserService(db)

    service.delete_user(user_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )