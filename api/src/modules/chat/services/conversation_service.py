from __future__ import annotations

import logging

from fastapi import (
    HTTPException,
    status,
)
from sqlalchemy.orm import Session

from src.modules.chat.models.conversation_model import (
    Conversation,
)
from src.modules.chat.repositories.conversation_repository import (
    ConversationRepository,
)

logger = logging.getLogger(__name__)


class ConversationService:
    """
    Handles conversation lifecycle.

    Responsibilities
    ----------------
    • Create conversation
    • Get conversation
    • List conversations
    • Rename conversation
    • Delete conversation
    • Generate first conversation title
    """

    DEFAULT_TITLE = "New Chat"
    MAX_TITLE_LENGTH = 255
    GENERATED_TITLE_LENGTH = 60

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.repository = ConversationRepository(db)

    # ==========================================================
    # Helpers
    # ==========================================================

    def _validate_title(
        self,
        title: str | None,
    ) -> str:
        """
        Validate and normalize a conversation title.
        """

        title = (title or "").strip()

        if not title:
            return self.DEFAULT_TITLE

        if len(title) > self.MAX_TITLE_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Conversation title cannot exceed {self.MAX_TITLE_LENGTH} characters.",
            )

        return title

    # ==========================================================
    # Create
    # ==========================================================

    async def create(
        self,
        *,
        user_id: int,
        title: str = DEFAULT_TITLE,
    ) -> Conversation:

        conversation = Conversation(
            user_id=user_id,
            title=self._validate_title(title),
        )

        conversation = await self.repository.create(
            conversation
        )

        logger.info(
            "Conversation %s created for user %s",
            conversation.id,
            user_id,
        )

        return conversation

    # ==========================================================
    # Get
    # ==========================================================

    async def get_by_id(
        self,
        *,
        conversation_id: str,
        user_id: int,
    ) -> Conversation:

        conversation = await self.repository.get_by_id(
            conversation_id
        )

        if conversation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found.",
            )

        if conversation.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied.",
            )

        return conversation

    # ==========================================================
    # List
    # ==========================================================

    async def get_all(
        self,
        *,
        user_id: int,
    ) -> list[Conversation]:

        return await self.repository.get_by_user(
            user_id
        )

    # ==========================================================
    # Rename
    # ==========================================================

    async def rename(
        self,
        *,
        conversation_id: str,
        user_id: int,
        title: str,
    ) -> Conversation:

        title = (title or "").strip()

        if not title:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Conversation title cannot be empty.",
            )

        if len(title) > self.MAX_TITLE_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Conversation title cannot exceed {self.MAX_TITLE_LENGTH} characters.",
            )

        conversation = await self.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        conversation.title = title

        conversation = await self.repository.update(
            conversation
        )

        logger.info(
            "Conversation %s renamed by user %s",
            conversation.id,
            user_id,
        )

        return conversation

    # ==========================================================
    # Delete
    # ==========================================================

    async def delete(
        self,
        *,
        conversation_id: str,
        user_id: int,
    ) -> None:

        conversation = await self.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        await self.repository.delete(
            conversation
        )

        logger.info(
            "Conversation %s deleted by user %s",
            conversation.id,
            user_id,
        )

    # ==========================================================
    # Title Generation
    # ==========================================================

    @classmethod
    def generate_title(
        cls,
        question: str,
    ) -> str:
        """
        Generate an initial conversation title.

        Later this can be replaced by an LLM.
        """

        question = (question or "").strip()

        if not question:
            return cls.DEFAULT_TITLE

        title = " ".join(question.split()[:6])

        if len(title) > cls.GENERATED_TITLE_LENGTH:
            title = title[: cls.GENERATED_TITLE_LENGTH - 3].rstrip() + "..."

        return title

    # ==========================================================
    # Update Title
    # ==========================================================

    async def update_title(
        self,
        *,
        conversation: Conversation,
        question: str,
    ) -> Conversation:

        if conversation.title != self.DEFAULT_TITLE:
            return conversation

        conversation.title = self.generate_title(
            question
        )

        conversation = await self.repository.update(
            conversation
        )

        logger.info(
            "Conversation %s title initialized.",
            conversation.id,
        )

        return conversation