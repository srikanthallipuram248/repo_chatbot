from sqlalchemy.orm import Session

from src.modules.chat.repositories.message_repository import (
    MessageRepository,
)


class ConversationMemory:

    def __init__(self, db: Session):

        self.repository = MessageRepository(db)

    async def load(
        self,
        conversation_id: str,
        limit: int = 10,
    ):

        limit = max(1, limit)

        messages = await self.repository.get_recent_by_conversation(
            conversation_id=conversation_id,
            limit=limit,
        )

        return list(reversed(messages))