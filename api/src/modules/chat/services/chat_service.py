from typing import Optional

from sqlalchemy.orm import Session

from src.ai.engine.ai_engine import AIEngine
from src.ai.memory.memory_service import MemoryService

from src.modules.chat.services.conversation_service import (
    ConversationService,
)
from src.modules.chat.services.message_service import (
    MessageService,
)

from src.modules.chat.schemas.responses.chat_response import ChatResponse

from src.core.logging import get_logger

logger = get_logger(__name__)


class ChatService:
    """
    Coordinates the complete chat workflow.

    Flow:
        1. Validate conversation
        2. Save user message
        3. Load conversation history
        4. Execute LangGraph
        5. Save assistant response
        6. Return result
    """

    # ---------------------------------------------------------
    # Shared Chat Graph
    # ---------------------------------------------------------

    # _graph = ChatGraph()

    def __init__(self, db: Session):

        self.db = db

        self.conversation_service = ConversationService(db)
        self.message_service = MessageService(db)
        self.memory = MemoryService(db)

        # self.graph = self._graph
        self.ai_engine = AIEngine(db)

    # ==========================================================
    # Normal Chat
    # ==========================================================

    async def chat(
        self,
        *,
        conversation_id: str,
        question: str,
        user_id: int,
        document_ids: Optional[list[int]] = None,
        image_ids: Optional[list[int]] = None,
        repository_id: str | None = None,
        web_search: bool = False,
    ) -> ChatResponse:

        question = question.strip()

        logger.info(
            "Processing chat request for conversation %s",
            conversation_id,
        )

        if not question:
            raise ValueError("Question cannot be empty.")

        history = await self._prepare_chat(
            conversation_id=conversation_id,
            question=question,
            user_id=user_id,
        )

        # -----------------------------------------------------
        # Execute Graph
        # -----------------------------------------------------

        try:
            result = await self.ai_engine.execute(
                user_id=user_id,
                conversation_id=conversation_id,
                question=question,
                history=history,
                document_ids=document_ids,
                image_ids=image_ids,
                repository_id=repository_id,
                web_search=web_search,
            )
        except Exception:
            logger.exception("ChatService failed")
            raise

        # -----------------------------------------------------
        # Save repository assistant response immediately
        # -----------------------------------------------------

        if result.metadata and result.metadata.get("repository_used"):
            await self._save_assistant_message(
                conversation_id=conversation_id,
                content=result.answer,
                sources=[],
                message_metadata=result.metadata,
            )

            return result

        logger.info(
            "Conversation %s completed | sources=%d",
            conversation_id,
            len(result.sources),
        )

        # -----------------------------------------------------
        # Save Assistant Message
        # -----------------------------------------------------

        if not (result.metadata and result.metadata.get("repository_used")):
            await self._save_assistant_message(
                conversation_id=conversation_id,
                content=result.answer or "",
                sources=result.sources,
                message_metadata=result.metadata,
            )

        return result

    # ==========================================================
    # Streaming Chat
    # ==========================================================

    async def stream_chat(
        self,
        *,
        conversation_id: str,
        question: str,
        user_id: int,
        document_ids: Optional[list[int]] = None,
        image_ids: Optional[list[int]] = None,
        repository_id: str | None = None,
        web_search: bool = False,
    ):

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        history = await self._prepare_chat(
            conversation_id=conversation_id,
            question=question,
            user_id=user_id,
        )

        full_answer = ""
        sources = []
        message_metadata = {}

        # -----------------------------------------------------
        # Execute Streaming Graph
        # -----------------------------------------------------

        async for event in self.ai_engine.stream(
            user_id=user_id,
            conversation_id=conversation_id,
            question=question,
            history=history,
            document_ids=document_ids,
            image_ids=image_ids,
            repository_id=repository_id,
            web_search=web_search,
        ):

            if event["type"] == "token":
                full_answer += event["content"]

            elif event["type"] == "sources":
                sources = event["content"]

            elif event["type"] == "metadata":
                message_metadata = event["content"]

            # Always forward the complete event
            yield event

            logger.debug(
                "Streaming answer length=%d characters, sources=%d",
                len(full_answer),
                len(sources),
            )
        # -----------------------------------------------------
        # Save Assistant Message
        # -----------------------------------------------------

        await self._save_assistant_message(
            conversation_id=conversation_id,
            content=full_answer,
            sources=sources,
            message_metadata=message_metadata,
        )

    # ===========================================
    # Helpers
    # ===========================================
    async def _prepare_chat(
        self,
        *,
        conversation_id: str,
        question: str,
        user_id: int,
    ):
        """
        Validate conversation, update title,
        save user message and load history.
        """
        print("\n========== _prepare_chat START ==========")
        print("Conversation ID:", conversation_id)
        print("User ID:", user_id)
        print("Question:", question)
        print("=========================================\n")

        conversation = await self.conversation_service.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id,
        )
        print("✓ Conversation found:", conversation.id)

        await self.conversation_service.update_title(
            conversation=conversation,
            question=question,
        )
        print("✓ Conversation title updated")

        print("Calling create_user_message()...")

        await self.message_service.create_user_message(
            conversation_id=conversation_id,
            content=question,
        )

        print("✓ create_user_message() finished")

        history = await self.memory.get_history(conversation_id)
        print("History loaded:", len(history))
        print("========== _prepare_chat END ==========\n")

        return history

    @staticmethod
    def _serialize_sources(
        sources,
    ):
        """
        Convert sources into serializable dictionaries.
        """

        return [
            source.model_dump() if hasattr(source, "model_dump") else source
            for source in sources
        ]

    async def _save_assistant_message(
        self,
        *,
        conversation_id: str,
        content: str,
        sources,
        message_metadata: dict | None = None,
    ) -> None:
        """
        Save assistant response.
        """

        try:

            serialized_sources = self._serialize_sources(sources)

            await self.message_service.create_assistant_message(
                conversation_id=conversation_id,
                content=content,
                sources=serialized_sources,
                message_metadata=message_metadata,
            )

        except Exception as e:
            logger.exception(
                "Failed to save assistant message: %s",
                e,
            )
