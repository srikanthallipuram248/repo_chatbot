"""
User Service

Contains all business logic related to users.
"""

from sqlalchemy.orm import Session

from src.core.security import (
    hash_password,
    verify_password,
)

from src.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)

from src.modules.users.models.user_model import User
from src.modules.users.repositories.user_repository import UserRepository

from src.modules.users.schemas.user_request import (
    ChangePasswordRequest,
    CreateUserRequest,
    UpdateUserRequest,
)

from src.modules.users.schemas.user_response import (
    UserListResponse,
    UserResponse,
)


class UserService:
    """
    User business logic.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.repository = UserRepository(db)

    # ======================================================
    # Private Helpers
    # ======================================================

    @staticmethod
    def _split_full_name(full_name: str) -> tuple[str, str]:
        """
        Split full name into first and last name.
        """

        names = full_name.strip().split(maxsplit=1)

        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ""

        return first_name, last_name

    # ======================================================
    # Create User
    # ======================================================

    def create_user(
        self,
        request: CreateUserRequest,
    ) -> UserResponse:

        if self.repository.exists_by_email(request.email):
            raise ConflictException(
                "Email already exists."
            )

        first_name, last_name = self._split_full_name(
            request.full_name,
        )

        user = User(
            first_name=first_name,
            last_name=last_name,
            email=request.email,
            password=hash_password(request.password),
        )

        created_user = self.repository.create(user)

        return UserResponse.model_validate(
            created_user,
        )

    # ======================================================
    # Get User
    # ======================================================

    def get_user(
        self,
        user_id: int,
    ) -> UserResponse:

        user = self.repository.get_by_id(user_id)

        if user is None:
            raise NotFoundException("User")

        return UserResponse.model_validate(user)

    # ======================================================
    # Get All Users
    # ======================================================

    def get_users(self) -> UserListResponse:

        users = self.repository.get_all()

        return UserListResponse(
            users=[
                UserResponse.model_validate(user)
                for user in users
            ],
            total=len(users),
        )

    # ======================================================
    # Update User
    # ======================================================

    def update_user(
        self,
        user_id: int,
        request: UpdateUserRequest,
    ) -> UserResponse:

        user = self.repository.get_by_id(user_id)

        if user is None:
            raise NotFoundException("User")

        update_data = request.model_dump(
            exclude_unset=True,
        )

        if (
            "email" in update_data
            and update_data["email"] != user.email
            and self.repository.exists_by_email(
                update_data["email"],
            )
        ):
            raise ConflictException(
                "Email already exists."
            )

        if "full_name" in update_data:

            first_name, last_name = self._split_full_name(
                update_data.pop("full_name"),
            )

            user.first_name = first_name
            user.last_name = last_name

        for key, value in update_data.items():
            setattr(user, key, value)

        updated_user = self.repository.update(user)

        return UserResponse.model_validate(
            updated_user,
        )

    # ======================================================
    # Delete User
    # ======================================================

    def delete_user(
        self,
        user_id: int,
    ) -> None:

        user = self.repository.get_by_id(user_id)

        if user is None:
            raise NotFoundException("User")

        self.repository.delete(user)

    # ======================================================
    # Change Password
    # ======================================================

    def change_password(
        self,
        user_id: int,
        request: ChangePasswordRequest,
    ) -> None:

        user = self.repository.get_by_id(user_id)

        if user is None:
            raise NotFoundException("User")

        # If ChangePasswordRequest contains current_password,
        # verify it before updating.
        if hasattr(request, "current_password"):
            if not verify_password(
                request.current_password,
                user.password,
            ):
                raise BadRequestException(
                    "Current password is incorrect."
                )

        user.password = hash_password(
            request.new_password,
        )

        self.repository.update(user)