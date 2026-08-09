from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.integrations.google_drive.models.google_oauth_state_model import (
    GoogleOAuthState,
)


class GoogleOAuthStateRepository:
    """
    Repository for temporary Google OAuth state records.

    Responsibilities
    ----------------
    - Create OAuth state
    - Retrieve OAuth state
    - Delete consumed OAuth state
    - Remove expired OAuth states
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.db = db

    # ==========================================================
    # Create
    # ==========================================================

    def create(
        self,
        oauth_state: GoogleOAuthState,
    ) -> GoogleOAuthState:
        self.db.add(oauth_state)
        self.db.commit()
        self.db.refresh(oauth_state)

        return oauth_state

    # ==========================================================
    # Get By State
    # ==========================================================

    def get_by_state(
        self,
        state: str,
    ) -> GoogleOAuthState | None:

        if not state:
            return None

        statement = (
            select(GoogleOAuthState)
            .where(
                GoogleOAuthState.state == state,
            )
        )

        return self.db.scalar(statement)

    # ==========================================================
    # Delete
    # ==========================================================

    def delete(
        self,
        oauth_state: GoogleOAuthState,
    ) -> None:

        self.db.delete(oauth_state)
        self.db.commit()

    # ==========================================================
    # Delete Expired
    # ==========================================================

    def delete_expired(
        self,
    ) -> None:

        expired_states = self.db.scalars(
            select(GoogleOAuthState).where(
                GoogleOAuthState.expires_at
                < datetime.utcnow()
            )
        ).all()

        for oauth_state in expired_states:
            self.db.delete(oauth_state)

        self.db.commit()