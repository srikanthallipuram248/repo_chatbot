"""
Authentication Service
"""

from jose import JWTError
from sqlalchemy.orm import Session

from src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)

from src.modules.authentication.schemas.auth_response import (
    TokenResponse,
)
from src.modules.users.repositories.user_repository import (
    UserRepository,
)


class AuthService:
    """
    Authentication business logic.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.repository = UserRepository(db)

    # ======================================================
    # Login
    # ======================================================

    def login(
        self,
        email: str,
        password: str,
    ) -> TokenResponse:
        """
        Authenticate user and issue access/refresh tokens.
        """

        user = self.repository.get_by_email(email)

        if user is None:
            raise ValueError(
                "Invalid email or password."
            )

        if not user.is_active:
            raise ValueError(
                "Your account has been disabled."
            )

        if not verify_password(
            password,
            user.password,
        ):
            raise ValueError(
                "Invalid email or password."
            )

        return TokenResponse(
            access_token=create_access_token(
                str(user.id),
            ),
            refresh_token=create_refresh_token(
                str(user.id),
            ),
            token_type="bearer",
        )

    # ======================================================
    # Refresh Token
    # ======================================================

    def refresh_token(
        self,
        refresh_token: str,
    ) -> TokenResponse:
        """
        Validate refresh token and issue a new access token.
        """

        try:

            payload = decode_token(
                refresh_token,
            )

            if payload.get("type") != "refresh":
                raise ValueError(
                    "Invalid refresh token."
                )

            user_id = payload.get("sub")

            if user_id is None:
                raise ValueError(
                    "Invalid refresh token."
                )

        except JWTError:
            raise ValueError(
                "Refresh token expired or invalid."
            )

        user = self.repository.get_by_id(
            int(user_id),
        )

        if user is None:
            raise ValueError(
                "User not found."
            )

        if not user.is_active:
            raise ValueError(
                "Your account has been disabled."
            )

        return TokenResponse(
            access_token=create_access_token(
                str(user.id),
            ),
            refresh_token=refresh_token,
            token_type="bearer",
        )