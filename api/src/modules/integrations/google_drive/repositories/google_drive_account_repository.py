from __future__ import annotations

from sqlalchemy.orm import Session

from src.modules.integrations.google_drive.models.google_drive_account_model import (
    GoogleDriveAccount,
)


class GoogleDriveAccountRepository:
    """
    Repository for Google Drive connected accounts.

    Responsibilities
    ----------------
    - CRUD operations
    - User/account ownership validation
    - Default account management
    - Token updates
    - Account activation/deactivation
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    # ==========================================================
    # Create
    # ==========================================================

    def create(
        self,
        account: GoogleDriveAccount,
    ) -> GoogleDriveAccount:
        """
        Create a Google Drive account.
        """

        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)

        return account

    # ==========================================================
    # Get By ID
    # ==========================================================

    def get_by_id(
        self,
        account_id: int,
    ) -> GoogleDriveAccount | None:
        """
        Return a Google Drive account by database ID.
        """

        return (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.id == account_id,
            )
            .first()
        )

    # ==========================================================
    # Get User Account
    # ==========================================================

    def get_user_account(
        self,
        user_id: int,
        account_id: int,
    ) -> GoogleDriveAccount | None:
        """
        Return an account only when it belongs to the
        specified application user.

        This method is the primary ownership check used
        by Google Drive operations.
        """

        return (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.id == account_id,
                GoogleDriveAccount.user_id == user_id,
            )
            .first()
        )

    # ==========================================================
    # Get By Google User ID
    # ==========================================================

    def get_by_google_user_id(
        self,
        google_user_id: str,
    ) -> GoogleDriveAccount | None:
        """
        Find an account by Google's user ID.
        """

        if not google_user_id:
            return None

        return (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.google_user_id
                == google_user_id,
            )
            .first()
        )

    # ==========================================================
    # Get By Email
    # ==========================================================

    def get_by_email(
        self,
        user_id: int,
        email: str,
    ) -> GoogleDriveAccount | None:
        """
        Find a Google Drive account belonging to a
        specific application user by Google email.
        """

        if not email:
            return None

        return (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.user_id == user_id,
                GoogleDriveAccount.email == email,
            )
            .first()
        )

    # ==========================================================
    # Get User Accounts
    # ==========================================================

    def get_user_accounts(
        self,
        user_id: int,
    ) -> list[GoogleDriveAccount]:
        """
        Return all active Google Drive accounts
        belonging to the specified application user.

        Default account is returned first.
        """

        return (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.user_id == user_id,
                GoogleDriveAccount.is_active.is_(True),
            )
            .order_by(
                GoogleDriveAccount.is_default.desc(),
                GoogleDriveAccount.email.asc(),
            )
            .all()
        )

    # ==========================================================
    # Get Default Account
    # ==========================================================

    def get_default_account(
        self,
        user_id: int,
    ) -> GoogleDriveAccount | None:
        """
        Return the active default Google Drive account
        for a user.
        """

        return (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.user_id == user_id,
                GoogleDriveAccount.is_default.is_(True),
                GoogleDriveAccount.is_active.is_(True),
            )
            .first()
        )

    # ==========================================================
    # Set Default Account
    # ==========================================================

    def set_default(
        self,
        user_id: int,
        account_id: int,
    ) -> GoogleDriveAccount:
        """
        Set an account as the user's default account.

        The account must:
        - exist
        - belong to the user
        - be active

        The operation is performed inside one transaction.
        """

        account = (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.id == account_id,
                GoogleDriveAccount.user_id == user_id,
                GoogleDriveAccount.is_active.is_(True),
            )
            .first()
        )

        if account is None:
            raise ValueError(
                "Google Drive account not found or inactive."
            )

        # Remove existing default.
        (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.user_id == user_id,
                GoogleDriveAccount.id != account_id,
            )
            .update(
                {
                    GoogleDriveAccount.is_default: False,
                },
                synchronize_session=False,
            )
        )

        # Set requested account as default.
        account.is_default = True

        self.db.commit()
        self.db.refresh(account)

        return account

    # ==========================================================
    # Update Tokens
    # ==========================================================

    def update_tokens(
        self,
        account_id: int,
        *,
        access_token: str,
        refresh_token: str | None,
        token_expiry,
    ) -> GoogleDriveAccount | None:
        """
        Update OAuth access/refresh token information.
        """

        account = self.get_by_id(account_id)

        if account is None:
            return None

        account.access_token = access_token

        # Google may not return a refresh token on every
        # refresh operation. Preserve the existing token.
        if refresh_token:
            account.refresh_token = refresh_token

        account.token_expiry = token_expiry

        self.db.commit()
        self.db.refresh(account)

        return account

    # ==========================================================
    # Activate / Deactivate
    # ==========================================================

    def set_active(
        self,
        user_id: int,
        account_id: int,
        is_active: bool,
    ) -> GoogleDriveAccount | None:
        """
        Activate or deactivate an account belonging to
        the specified user.
        """

        account = self.get_user_account(
            user_id=user_id,
            account_id=account_id,
        )

        if account is None:
            return None

        account.is_active = is_active

        # If an account is being deactivated, it must no
        # longer remain the default account.
        if not is_active:
            account.is_default = False

        self.db.commit()
        self.db.refresh(account)

        return account

    # ==========================================================
    # Delete
    # ==========================================================

    def delete(
        self,
        account: GoogleDriveAccount,
    ) -> None:
        """
        Permanently delete a Google Drive account record.
        """

        self.db.delete(account)
        self.db.commit()

    # ==========================================================
    # Update
    # ==========================================================

    def update(
        self,
        account: GoogleDriveAccount,
    ) -> GoogleDriveAccount:
        """
        Persist changes made to an existing account.
        """

        self.db.commit()
        self.db.refresh(account)

        return account