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
    - Default account management
    - Token updates
    """

    def __init__(self, db: Session):
        self.db = db

    # ==========================================================
    # Create
    # ==========================================================

    def create(
        self,
        account: GoogleDriveAccount,
    ) -> GoogleDriveAccount:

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

        return (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.id == account_id,
            )
            .first()
        )
    
    # ==========================================================
    # Get USER ACCOUNT
    # ==========================================================
    def get_user_account(
        self,
        user_id: int,
        account_id: int,
    ) -> GoogleDriveAccount | None:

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
    ) -> None:

        (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.user_id == user_id,
            )
            .update(
                {
                    GoogleDriveAccount.is_default: False,
                },
                synchronize_session=False,
            )
        )

        (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.id == account_id,
                GoogleDriveAccount.user_id == user_id,
            )
            .update(
                {
                    GoogleDriveAccount.is_default: True,
                },
                synchronize_session=False,
            )
        )

        self.db.commit()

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

        account = self.get_by_id(account_id)

        if not account:
            return None

        account.access_token = access_token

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
    ) -> None:

        (
            self.db.query(GoogleDriveAccount)
            .filter(
                GoogleDriveAccount.id == account_id,
                GoogleDriveAccount.user_id == user_id,
            )
            .update(
                {
                    GoogleDriveAccount.is_active: is_active,
                },
                synchronize_session=False,
            )
        )

        self.db.commit()

    # ==========================================================
    # Delete
    # ==========================================================

    def delete(
        self,
        account: GoogleDriveAccount,
    ) -> None:

        self.db.delete(account)
        self.db.commit()
        
    # ==========================================================
    # Update
    # ==========================================================
    def update(
        self,
        account: GoogleDriveAccount,
    ) -> GoogleDriveAccount:

        self.db.commit()
        self.db.refresh(account)

        return account