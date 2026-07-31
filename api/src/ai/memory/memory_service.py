from sqlalchemy.orm import Session

from src.ai.memory.conversation_memory import (
    ConversationMemory,
)
from src.ai.memory.history_formatter import (
    HistoryFormatter,
)


class MemoryService:
    """
    Handles conversation history retrieval and formatting.
    """

    _formatter = HistoryFormatter()

    def __init__(self, db: Session):

        self.memory = ConversationMemory(db)
        self.formatter = self._formatter

    async def get_history(
        self,
        conversation_id: str,
    ) -> list[dict]:
        """
        Load and format conversation history.
        """

        messages = await self.memory.load(
            conversation_id
        )

        return self.formatter.format(messages)