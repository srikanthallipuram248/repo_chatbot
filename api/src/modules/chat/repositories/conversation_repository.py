from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.chat.models.conversation_model import Conversation


class ConversationRepository:
    """
    Repository responsible for Conversation persistence.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.db = db

    # ==========================================================
    # Create
    # ==========================================================

    async def create(
        self,
        conversation: Conversation,
    ) -> Conversation:
        """
        Persist a new conversation.
        """

        self.db.add(conversation)
        self.db.flush()
        self.db.commit()
        self.db.refresh(conversation)

        return conversation

    # ==========================================================
    # Get by ID
    # ==========================================================

    async def get_by_id(
        self,
        conversation_id: UUID | str,
    ) -> Conversation | None:
        """
        Retrieve a conversation by its ID.
        """

        result = self.db.execute(
            select(Conversation).where(
                Conversation.id == str(conversation_id)
            )
        )

        return result.scalar_one_or_none()

    # ==========================================================
    # Get by User
    # ==========================================================

    async def get_by_user(
        self,
        user_id: int,
    ) -> list[Conversation]:
        """
        Retrieve all conversations for a user.
        """

        result = self.db.execute(
            select(Conversation)
            .where(
                Conversation.user_id == user_id
            )
            .order_by(
                Conversation.updated_at.desc()
            )
        )

        return list(result.scalars().all())

    # ==========================================================
    # Update
    # ==========================================================

    async def update(
        self,
        conversation: Conversation,
    ) -> Conversation:
        """
        Persist updates to a conversation.
        """

        self.db.flush()
        self.db.commit()
        self.db.refresh(conversation)

        return conversation

    # ==========================================================
    # Delete
    # ==========================================================

    async def delete(
        self,
        conversation: Conversation,
    ) -> None:
        """
        Delete a conversation.
        """

        self.db.delete(conversation)
        self.db.commit()