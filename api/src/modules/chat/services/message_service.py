from __future__ import annotations

import logging

from fastapi import (
    HTTPException,
    status,
)
from sqlalchemy.orm import Session

from src.modules.chat.enums.message_role import MessageRole
from src.modules.chat.models.message_model import Message
from src.modules.chat.repositories.message_repository import (
    MessageRepository,
)
from src.modules.chat.services.conversation_service import (
    ConversationService,
)

logger = logging.getLogger(__name__)


class MessageService:
    """
    Handles conversation messages.

    Responsibilities
    ----------------
    • Create user messages
    • Create assistant messages
    • Retrieve conversation history
    • Delete conversation messages
    """

    MAX_MESSAGE_LENGTH = 50000

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.repository = MessageRepository(db)
        self.conversation_service = ConversationService(db)

    # ==========================================================
    # Helpers
    # ==========================================================

    def _validate_content(
        self,
        content: str | None,
        *,
        field_name: str = "Message",
    ) -> str:
        """
        Validate and normalize message content.
        """

        content = (content or "").strip()

        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field_name} content cannot be empty.",
            )

        if len(content) > self.MAX_MESSAGE_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"{field_name} content cannot exceed "
                    f"{self.MAX_MESSAGE_LENGTH} characters."
                ),
            )

        return content

    # ==========================================================
    # User Message
    # ==========================================================

    async def create_user_message(
        self,
        *,
        conversation_id: str,
        content: str,
    ) -> Message:
        """
        Store a user message.
        """

        print("\n========== create_user_message ==========")
        print("Conversation:", conversation_id)
        print("Content:", content)

        message = Message(
            conversation_id=conversation_id,
            role=MessageRole.USER,
            content=self._validate_content(
                content,
                field_name="Message",
            ),
        )

        message = await self.repository.create(
            message
        )
        print("✓ User message saved")
        print("Message ID:", message.id)
        print("========================================\n")

        logger.info(
            "User message created for conversation %s",
            conversation_id,
        )

        return message

    # ==========================================================
    # Assistant Message
    # ==========================================================

    async def create_assistant_message(
        self,
        *,
        conversation_id: str,
        content: str,
        sources: list | None = None,
        message_metadata: dict | None = None,
    ) -> Message:
        """
        Store an assistant message.
        """

        print("\n========== create_assistant_message ==========")
        print("Conversation:", conversation_id)
        print("Content length:", len(content))

        message = Message(
            conversation_id=conversation_id,
            role=MessageRole.ASSISTANT,
            content=self._validate_content(
                content,
                field_name="Assistant response",
            ),
            sources=sources or [],
            message_metadata=message_metadata or {},
        )

        message = await self.repository.create(
            message
        )
        print("✓ Assistant message saved")
        print("Message ID:", message.id)
        print("=============================================\n")

        logger.info(
            "Assistant message created for conversation %s",
            conversation_id,
        )

        return message

    # ==========================================================
    # History
    # ==========================================================

    async def get_history(
        self,
        *,
        conversation_id: str,
        user_id: int,
    ) -> list[Message]:
        """
        Get all messages for a conversation.
        """

        await self.conversation_service.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        messages = await self.repository.get_by_conversation(
            conversation_id
        )

        logger.info(
            "Retrieved %d messages for conversation %s",
            len(messages),
            conversation_id,
        )

        return messages

    # ==========================================================
    # Delete
    # ==========================================================

    async def delete_conversation_messages(
        self,
        *,
        conversation_id: str,
    ) -> None:
        """
        Delete all messages for a conversation.
        """

        await self.repository.delete_by_conversation(
            conversation_id
        )

        logger.info(
            "Deleted all messages for conversation %s",
            conversation_id,
        )