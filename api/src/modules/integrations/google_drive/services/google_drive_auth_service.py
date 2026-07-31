from __future__ import annotations

from datetime import datetime, timedelta
from urllib.parse import urlencode

import httpx

from sqlalchemy.orm import Session

from src.core.config import settings

from src.modules.integrations.google_drive.constants import (
    ACCESS_TYPE,
    PROMPT,
    RESPONSE_TYPE,
    GOOGLE_USER_INFO_URL,
)

from src.modules.integrations.google_drive.models.google_drive_account_model import (
    GoogleDriveAccount,
)

from src.modules.integrations.google_drive.repositories.google_drive_account_repository import (
    GoogleDriveAccountRepository,
)


class GoogleDriveAuthService:

    def __init__(self, db: Session):

        self.db = db

        self.repository = GoogleDriveAccountRepository(db)

        self.client = httpx.Client(timeout=30)
    
    def get_authorization_url(
        self,
        state: str,
    ) -> str:

        print("=" * 80)
        print("CLIENT ID:", settings.google_drive.GOOGLE_CLIENT_ID)
        print("REDIRECT URI:", settings.google_drive.GOOGLE_REDIRECT_URI)
        print("SCOPES:", settings.google_drive.scopes)
        print("=" * 80)

        params = {
            "client_id": settings.google_drive.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.google_drive.GOOGLE_REDIRECT_URI,
            "response_type": RESPONSE_TYPE,
            "scope": " ".join(settings.google_drive.scopes),
            "access_type": ACCESS_TYPE,
            "prompt": PROMPT,
            "state": state,
            "include_granted_scopes": "true",
        }

        url = (
            f"{settings.google_drive.GOOGLE_AUTH_URI}"
            f"?{urlencode(params)}"
        )

        print(url)

        return url
        
    
    def exchange_code_for_tokens(
        self,
        code: str,
    ) -> dict:

        payload = {
            "code": code,
            "client_id": settings.google_drive.GOOGLE_CLIENT_ID,
            "client_secret": settings.google_drive.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.google_drive.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        response = self.client.post(
            settings.google_drive.GOOGLE_TOKEN_URI,
            data=payload,
        )

        response.raise_for_status()

        return response.json()
    
    def get_google_user_info(
        self,
        access_token: str,
    ) -> dict:

        response = self.client.get(
            GOOGLE_USER_INFO_URL,
            headers={
                "Authorization": f"Bearer {access_token}"
            },
        )

        response.raise_for_status()

        return response.json()
    
    
    def connect_account(
        self,
        user_id: int,
        authorization_code: str,
    ) -> GoogleDriveAccount:

        token_data = self.exchange_code_for_tokens(
            authorization_code,
        )

        user_info = self.get_google_user_info(
            token_data["access_token"],
        )

        account = self.repository.get_by_email(
            user_id=user_id,
            email=user_info["email"],
        )

        expires_at = datetime.utcnow() + timedelta(
            seconds=token_data.get("expires_in", 3600)
        )

        if account:

            account.google_user_id = user_info["id"]
            account.display_name = user_info.get("name")
            account.access_token = token_data["access_token"]

            if token_data.get("refresh_token"):
                account.refresh_token = token_data["refresh_token"]

            account.token_expiry = expires_at
            account.is_active = True

            return self.repository.update(account)

        is_default = (
            self.repository.get_default_account(user_id)
            is None
        )

        account = GoogleDriveAccount(
            user_id=user_id,
            google_user_id=user_info["id"],
            email=user_info["email"],
            display_name=user_info.get("name"),
            access_token=token_data["access_token"],
            refresh_token=token_data.get("refresh_token"),
            token_expiry=expires_at,
            is_default=is_default,
            is_active=True,
        )

        return self.repository.create(account)
    
    
    
    def refresh_access_token(
        self,
        account: GoogleDriveAccount,
    ) -> GoogleDriveAccount:

        if not account.refresh_token:
            raise ValueError("Refresh token not available.")

        payload = {
            "client_id": settings.google_drive.GOOGLE_CLIENT_ID,
            "client_secret": settings.google_drive.GOOGLE_CLIENT_SECRET,
            "refresh_token": account.refresh_token,
            "grant_type": "refresh_token",
        }

        response = self.client.post(
            settings.google_drive.GOOGLE_TOKEN_URI,
            data=payload,
        )

        response.raise_for_status()

        token = response.json()

        account.access_token = token["access_token"]

        account.token_expiry = datetime.utcnow() + timedelta(
            seconds=token.get("expires_in", 3600)
        )

        return self.repository.update(account)
    
    
    def get_valid_access_token(
        self,
        account_id: int,
    ) -> str:

        account = self.repository.get_by_id(account_id)

        if account is None:
            raise ValueError("Google account not found.")

        if account.token_expiry is None:
            return account.access_token

        if datetime.utcnow() >= account.token_expiry:
            account = self.refresh_access_token(account)

        return account.access_token
    
    
    def disconnect_account(
        self,
        user_id: int,
        account_id: int,
    ) -> None:

        account = self.repository.get_user_account(
            user_id=user_id,
            account_id=account_id,
        )

        if account is None:
            raise ValueError("Google account not found.")

        account.is_active = False

        self.repository.update(account)
    

    def get_user_accounts(
        self,
        user_id: int,
    ):
        return self.repository.get_user_accounts(
            user_id
        )


    def set_default_account(
        self,
        user_id: int,
        account_id: int,
    ):
        self.repository.set_default(
            user_id,
            account_id,
        )
