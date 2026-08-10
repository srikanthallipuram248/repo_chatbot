from __future__ import annotations

from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from sqlalchemy.orm import Session

from src.core.config import settings
from src.core.logging import get_logger

from src.modules.integrations.google_drive.constants import (
    ACCESS_TYPE,
    GOOGLE_USER_INFO_URL,
    PROMPT,
    RESPONSE_TYPE,
)

from src.modules.integrations.google_drive.models.google_drive_account_model import (
    GoogleDriveAccount,
)

from src.modules.integrations.google_drive.repositories.google_drive_account_repository import (
    GoogleDriveAccountRepository,
)


logger = get_logger(__name__)


class GoogleDriveAuthService:
    """
    Generic Google Drive OAuth and token management service.

    Responsibilities
    ----------------
    1. Build Google OAuth authorization URL
    2. Exchange authorization code for tokens
    3. Retrieve Google user information
    4. Create/update connected Drive accounts
    5. Refresh expired access tokens
    6. Return valid access tokens
    7. Disconnect Drive accounts
    8. Manage user's connected accounts

    This service does NOT:
    - download files
    - parse files
    - index documents
    - generate embeddings
    - access Qdrant
    - answer chat questions
    """

    # Refresh slightly before actual expiration.
    # This avoids requests failing because a token expires
    # between checking the token and calling Google Drive.
    TOKEN_REFRESH_BUFFER_SECONDS = 60

    HTTP_TIMEOUT_SECONDS = 30

    # ==========================================================
    # Initialization
    # ==========================================================

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.repository = (
            GoogleDriveAccountRepository(db)
        )

        self.client = httpx.Client(
            timeout=self.HTTP_TIMEOUT_SECONDS,
        )

    # ==========================================================
    # Cleanup
    # ==========================================================

    def close(self) -> None:
        """
        Close the HTTP client.
        """

        try:
            self.client.close()

        except Exception:
            logger.exception(
                "Failed to close Google OAuth HTTP client."
            )

    # ==========================================================
    # OAuth Authorization URL
    # ==========================================================

    def get_authorization_url(
        self,
        state: str,
    ) -> str:
        """
        Build the Google OAuth authorization URL.

        The state value is supplied by the caller and must be
        validated by the callback layer.
        """

        state = str(state).strip()

        if not state:
            raise ValueError(
                "OAuth state cannot be empty."
            )

        google_settings = (
            settings.google_drive
        )

        params = {
            "client_id": (
                google_settings.GOOGLE_CLIENT_ID
            ),
            "redirect_uri": (
                google_settings.GOOGLE_REDIRECT_URI
            ),
            "response_type": RESPONSE_TYPE,
            "scope": " ".join(
                google_settings.scopes
            ),
            "access_type": ACCESS_TYPE,
            "prompt": PROMPT,
            "state": state,
            "include_granted_scopes": "true",
        }

        url = (
            f"{google_settings.GOOGLE_AUTH_URI}"
            f"?{urlencode(params)}"
        )

        logger.info(
            "Generated Google Drive OAuth authorization URL."
        )

        return url

    # ==========================================================
    # Authorization Code → Tokens
    # ==========================================================

    def exchange_code_for_tokens(
        self,
        code: str,
    ) -> dict:
        """
        Exchange Google's one-time authorization code
        for access and refresh tokens.
        """

        code = str(code).strip()

        if not code:
            raise ValueError(
                "Google authorization code cannot be empty."
            )

        google_settings = (
            settings.google_drive
        )

        payload = {
            "code": code,
            "client_id": (
                google_settings.GOOGLE_CLIENT_ID
            ),
            "client_secret": (
                google_settings.GOOGLE_CLIENT_SECRET
            ),
            "redirect_uri": (
                google_settings.GOOGLE_REDIRECT_URI
            ),
            "grant_type": "authorization_code",
        }

        try:

            response = self.client.post(
                google_settings.GOOGLE_TOKEN_URI,
                data=payload,
            )

            response.raise_for_status()

            token_data = response.json()

        except httpx.HTTPStatusError as exc:

            logger.error(
                "Google OAuth token exchange failed | "
                "status=%s response=%s",
                exc.response.status_code,
                exc.response.text[:500],
            )

            raise ValueError(
                "Google authorization code could not be exchanged."
            ) from exc

        except httpx.HTTPError as exc:

            logger.exception(
                "Google OAuth token request failed."
            )

            raise ValueError(
                "Unable to communicate with Google OAuth."
            ) from exc

        if not isinstance(
            token_data,
            dict,
        ):
            raise ValueError(
                "Google returned an invalid token response."
            )

        access_token = token_data.get(
            "access_token"
        )

        if not access_token:
            raise ValueError(
                "Google OAuth response did not contain an access token."
            )

        return token_data

    # ==========================================================
    # Google User Information
    # ==========================================================

    def get_google_user_info(
        self,
        access_token: str,
    ) -> dict:
        """
        Retrieve the authenticated Google user's profile.
        """

        access_token = (
            str(access_token).strip()
        )

        if not access_token:
            raise ValueError(
                "Google access token cannot be empty."
            )

        try:

            response = self.client.get(
                GOOGLE_USER_INFO_URL,
                headers={
                    "Authorization": (
                        f"Bearer {access_token}"
                    )
                },
            )

            response.raise_for_status()

            user_info = response.json()

        except httpx.HTTPStatusError as exc:

            logger.error(
                "Google user-info request failed | "
                "status=%s",
                exc.response.status_code,
            )

            raise ValueError(
                "Unable to retrieve Google user information."
            ) from exc

        except httpx.HTTPError as exc:

            logger.exception(
                "Google user-info request failed."
            )

            raise ValueError(
                "Unable to communicate with Google user-info API."
            ) from exc

        if not isinstance(
            user_info,
            dict,
        ):
            raise ValueError(
                "Google returned invalid user information."
            )

        email = user_info.get(
            "email"
        )

        google_user_id = user_info.get(
            "id"
        )

        if not email or not google_user_id:
            raise ValueError(
                "Google user information is incomplete."
            )

        return user_info

    # ==========================================================
    # Connect Account
    # ==========================================================

    def connect_account(
        self,
        user_id: int,
        authorization_code: str,
    ) -> GoogleDriveAccount:
        """
        Connect or reconnect a Google Drive account.

        Existing accounts are updated instead of creating
        duplicate records.

        Important:
        Google may not return a refresh token on subsequent
        OAuth authorizations. Therefore, an existing refresh
        token is preserved when Google does not send a new one.
        """

        if not user_id:
            raise ValueError(
                "User ID is required."
            )

        # ------------------------------------------------------
        # Exchange authorization code
        # ------------------------------------------------------

        token_data = (
            self.exchange_code_for_tokens(
                authorization_code,
            )
        )

        access_token = token_data.get(
            "access_token"
        )

        if not access_token:
            raise ValueError(
                "Google did not return an access token."
            )

        # ------------------------------------------------------
        # Retrieve Google profile
        # ------------------------------------------------------

        user_info = (
            self.get_google_user_info(
                access_token,
            )
        )

        email = user_info.get(
            "email"
        )

        google_user_id = user_info.get(
            "id"
        )

        if not email or not google_user_id:
            raise ValueError(
                "Google account information is incomplete."
            )

        # ------------------------------------------------------
        # Calculate expiry
        # ------------------------------------------------------

        expires_in = self._get_expires_in(
            token_data
        )

        expires_at = (
            self._utc_now()
            + timedelta(
                seconds=expires_in
            )
        )

        # ------------------------------------------------------
        # Find existing account
        # ------------------------------------------------------

        account = (
            self.repository.get_by_email(
                user_id=user_id,
                email=email,
            )
        )

        if account:

            account.google_user_id = (
                google_user_id
            )

            account.display_name = (
                user_info.get("name")
            )

            account.access_token = (
                access_token
            )

            # Google may omit refresh_token on
            # subsequent authorization.
            new_refresh_token = (
                token_data.get(
                    "refresh_token"
                )
            )

            if new_refresh_token:
                account.refresh_token = (
                    new_refresh_token
                )

            account.token_expiry = (
                expires_at
            )

            account.is_active = True

            updated_account = (
                self.repository.update(
                    account
                )
            )

            logger.info(
                "Google Drive account reconnected | "
                "user=%s account=%s email=%s",
                user_id,
                updated_account.id,
                email,
            )

            return updated_account

        # ------------------------------------------------------
        # Determine default account
        # ------------------------------------------------------

        is_default = (
            self.repository
            .get_default_account(
                user_id
            )
            is None
        )

        # ------------------------------------------------------
        # Create account
        # ------------------------------------------------------

        account = GoogleDriveAccount(
            user_id=user_id,
            google_user_id=google_user_id,
            email=email,
            display_name=user_info.get(
                "name"
            ),
            access_token=access_token,
            refresh_token=token_data.get(
                "refresh_token"
            ),
            token_expiry=expires_at,
            is_default=is_default,
            is_active=True,
        )

        created_account = (
            self.repository.create(
                account
            )
        )

        logger.info(
            "Google Drive account connected | "
            "user=%s account=%s email=%s",
            user_id,
            created_account.id,
            email,
        )

        return created_account

    # ==========================================================
    # Refresh Access Token
    # ==========================================================

    def refresh_access_token(
        self,
        account: GoogleDriveAccount,
    ) -> GoogleDriveAccount:
        """
        Refresh an expired Google access token.
        """

        if not account.refresh_token:
            raise ValueError(
                "Google refresh token is not available. "
                "Reconnect the Google Drive account."
            )

        google_settings = (
            settings.google_drive
        )

        payload = {
            "client_id": (
                google_settings.GOOGLE_CLIENT_ID
            ),
            "client_secret": (
                google_settings.GOOGLE_CLIENT_SECRET
            ),
            "refresh_token": (
                account.refresh_token
            ),
            "grant_type": "refresh_token",
        }

        try:

            response = self.client.post(
                google_settings.GOOGLE_TOKEN_URI,
                data=payload,
            )

            response.raise_for_status()

            token_data = response.json()

        except httpx.HTTPStatusError as exc:

            logger.error(
                "Google token refresh failed | "
                "account=%s status=%s",
                account.id,
                exc.response.status_code,
            )

            account.is_active = False

            self.repository.update(
                account
            )

            raise ValueError(
                "Google Drive authorization expired. "
                "Please reconnect the account."
            ) from exc

        except httpx.HTTPError as exc:

            logger.exception(
                "Google token refresh request failed | "
                "account=%s",
                account.id,
            )

            raise ValueError(
                "Unable to refresh Google Drive authorization."
            ) from exc

        access_token = token_data.get(
            "access_token"
        )

        if not access_token:
            raise ValueError(
                "Google token refresh response "
                "did not contain an access token."
            )

        # Google normally returns a new access token
        # but may omit refresh_token.
        account.access_token = (
            access_token
        )

        account.token_expiry = (
            self._utc_now()
            + timedelta(
                seconds=self._get_expires_in(
                    token_data
                )
            )
        )

        account.is_active = True

        updated_account = (
            self.repository.update(
                account
            )
        )

        logger.info(
            "Google Drive access token refreshed | "
            "account=%s",
            account.id,
        )

        return updated_account

    # ==========================================================
    # Get Valid Access Token
    # ==========================================================

    def get_valid_access_token(
        self,
        account_id: int,
    ) -> str:
        """
        Return a currently valid access token.

        Refreshes the token automatically when it is:
        - expired
        - about to expire
        - missing an expiry timestamp
        """

        account = (
            self.repository.get_by_id(
                account_id
            )
        )

        if account is None:
            raise ValueError(
                "Google Drive account not found."
            )

        if not account.is_active:
            raise ValueError(
                "Google Drive account is inactive. "
                "Reconnect the account."
            )

        if not account.access_token:
            raise ValueError(
                "Google Drive access token is missing. "
                "Reconnect the account."
            )

        # ------------------------------------------------------
        # No expiry information
        # ------------------------------------------------------

        if account.token_expiry is None:

            return account.access_token

        # ------------------------------------------------------
        # Normalize datetime
        # ------------------------------------------------------

        expiry = self._normalize_datetime(
            account.token_expiry
        )

        now = self._utc_now()

        refresh_at = (
            expiry
            - timedelta(
                seconds=(
                    self.TOKEN_REFRESH_BUFFER_SECONDS
                )
            )
        )

        # ------------------------------------------------------
        # Refresh before expiration
        # ------------------------------------------------------

        if now >= refresh_at:

            account = (
                self.refresh_access_token(
                    account
                )
            )

        return account.access_token

    # ==========================================================
    # Disconnect Account
    # ==========================================================

    def disconnect_account(
        self,
        user_id: int,
        account_id: int,
    ) -> None:
        """
        Deactivate a Google Drive account belonging
        to the specified user.
        """

        account = (
            self.repository.get_user_account(
                user_id=user_id,
                account_id=account_id,
            )
        )

        if account is None:
            raise ValueError(
                "Google Drive account not found."
            )

        account.is_active = False

        self.repository.update(
            account
        )

        logger.info(
            "Google Drive account disconnected | "
            "user=%s account=%s",
            user_id,
            account_id,
        )

    # ==========================================================
    # User Accounts
    # ==========================================================

    def get_user_accounts(
        self,
        user_id: int,
    ):
        """
        Return all Google Drive accounts belonging
        to the user.
        """

        return (
            self.repository.get_user_accounts(
                user_id
            )
        )

    # ==========================================================
    # Default Account
    # ==========================================================

    def get_default_account(
        self,
        user_id: int,
    ):
        """
        Return the active default Google Drive account for a user.

        Account ownership and active/default filtering remain inside
        the repository layer. The service only exposes that contract
        to downstream Google Drive capabilities.
        """

        if user_id is None:
            raise ValueError(
                "user_id is required to resolve a Google Drive account."
            )

        return self.repository.get_default_account(
            user_id,
        )

    # ==========================================================
    # Set Default Account
    # ==========================================================

    def set_default_account(
        self,
        user_id: int,
        account_id: int,
    ):
        """
        Set a user's Google Drive account as default.

        The repository is responsible for ensuring that
        the account belongs to the user.
        """

        return self.repository.set_default(
            user_id,
            account_id,
        )

    # ==========================================================
    # Helpers
    # ==========================================================

    @staticmethod
    def _utc_now() -> datetime:
        """
        Return timezone-aware UTC datetime.
        """

        return datetime.now(
            timezone.utc
        )

    @staticmethod
    def _normalize_datetime(
        value: datetime,
    ) -> datetime:
        """
        Normalize database datetime values to
        timezone-aware UTC.

        PostgreSQL configurations may return either
        naive or aware datetime values depending on
        the column configuration.
        """

        if value.tzinfo is None:

            return value.replace(
                tzinfo=timezone.utc
            )

        return value.astimezone(
            timezone.utc
        )

    @staticmethod
    def _get_expires_in(
        token_data: dict,
    ) -> int:
        """
        Safely extract Google's expires_in value.
        """

        raw_value = token_data.get(
            "expires_in",
            3600,
        )

        try:

            expires_in = int(
                raw_value
            )

        except (
            TypeError,
            ValueError,
        ):

            expires_in = 3600

        # Prevent an invalid/negative expiry
        # from immediately breaking token handling.
        return max(
            expires_in,
            60,
        )