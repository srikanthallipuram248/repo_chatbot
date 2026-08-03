from __future__ import annotations

from uuid import UUID

from sqlalchemy import (
    delete,
    select,
)
from sqlalchemy.orm import Session

from src.modules.chat.models.message_model import Message


class MessageRepository:
    """
    Repository responsible for Message persistence.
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
        message: Message,
    ) -> Message:
        """
        Persist a new message.
        """

        print("\n========== MessageRepository.create ==========")
        print("Conversation:", message.conversation_id)
        print("Role:", message.role)
        print("Content:", message.content[:100])

        self.db.add(message)

        try:
            print("Flushing session...")
            self.db.flush()
            self.db.commit()
            print("Commit successful")
            self.db.refresh(message)
            print("Refresh successful")
            print("Message ID:", message.id)
            print("=============================================\n")
            
        except Exception as e:
            print("DATABASE ERROR:", e)
            self.db.rollback()
            raise

        return message

    # ==========================================================
    # Get Conversation Messages
    # ==========================================================

    async def get_by_conversation(
        self,
        conversation_id: UUID | str,
    ) -> list[Message]:
        """
        Retrieve all messages for a conversation.
        """

        result = self.db.execute(
            select(Message)
            .where(
                Message.conversation_id == str(conversation_id)
            )
            .order_by(
                Message.created_at.asc()
            )
        )

        return list(result.scalars().all())

    # ==========================================================
    # Get Recent Messages
    # ==========================================================

    async def get_recent_by_conversation(
        self,
        conversation_id: UUID | str,
        limit: int = 10,
    ) -> list[Message]:
        """
        Retrieve the most recent messages in chronological order.
        """

        result = self.db.execute(
            select(Message)
            .where(
                Message.conversation_id == str(conversation_id)
            )
            .order_by(
                Message.created_at.desc()
            )
            .limit(limit)
        )

        # Reverse so the LLM receives oldest → newest.
        return list(reversed(result.scalars().all()))

    # ==========================================================
    # Delete Message
    # ==========================================================

    async def delete(
        self,
        message: Message,
    ) -> None:
        """
        Delete a single message.
        """

        self.db.delete(message)

        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    # ==========================================================
    # Delete Conversation Messages
    # ==========================================================

    async def delete_by_conversation(
        self,
        conversation_id: UUID | str,
    ) -> None:
        """
        Delete all messages belonging to a conversation.
        """

        try:
            self.db.execute(
                delete(Message).where(
                    Message.conversation_id == str(conversation_id)
                )
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise