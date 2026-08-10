from __future__ import annotations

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
        4. Execute AIEngine
        5. Save assistant response
        6. Return result

    The service remains generic and does not inspect the
    user's question or contain source-specific routing logic.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.conversation_service = ConversationService(
            db
        )

        self.message_service = MessageService(
            db
        )

        self.memory = MemoryService(
            db
        )

        self.ai_engine = AIEngine(
            db
        )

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
        database_connection_id: str | None = None,
        web_search: bool = False,
    ) -> ChatResponse:

        question = question.strip()

        logger.info(
            "Processing chat request | conversation=%s",
            conversation_id,
        )

        if not question:
            raise ValueError(
                "Question cannot be empty."
            )

        history = await self._prepare_chat(
            conversation_id=conversation_id,
            question=question,
            user_id=user_id,
        )

        # ------------------------------------------------------
        # Execute AI Engine
        # ------------------------------------------------------

        try:

            result = await self.ai_engine.execute(
                user_id=user_id,
                conversation_id=conversation_id,
                question=question,
                history=history,
                document_ids=document_ids,
                image_ids=image_ids,
                repository_id=repository_id,
                database_connection_id=database_connection_id,
                web_search=web_search,
            )

        except Exception:

            logger.exception(
                "ChatService failed."
            )

            raise

        # ------------------------------------------------------
        # Save Assistant Response
        # ------------------------------------------------------

        await self._save_assistant_message(
            conversation_id=conversation_id,
            content=result.answer or "",
            sources=result.sources,
            message_metadata=result.metadata,
        )

        logger.info(
            "Conversation completed | conversation=%s | sources=%d",
            conversation_id,
            len(result.sources),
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
        database_connection_id: str | None = None,
        web_search: bool = False,
    ):

        question = question.strip()

        if not question:
            raise ValueError(
                "Question cannot be empty."
            )

        history = await self._prepare_chat(
            conversation_id=conversation_id,
            question=question,
            user_id=user_id,
        )

        full_answer = ""

        sources = []

        message_metadata = {}

        # ------------------------------------------------------
        # Execute Streaming AI Engine
        # ------------------------------------------------------

        async for event in self.ai_engine.stream(
            user_id=user_id,
            conversation_id=conversation_id,
            question=question,
            history=history,
            document_ids=document_ids,
            image_ids=image_ids,
            repository_id=repository_id,
            database_connection_id=database_connection_id,
            web_search=web_search,
        ):

            event_type = event.get(
                "type"
            )

            # --------------------------------------------------
            # Token
            # --------------------------------------------------

            if event_type == "token":

                full_answer += str(
                    event.get(
                        "content",
                        "",
                    )
                )

            # --------------------------------------------------
            # Sources
            # --------------------------------------------------

            elif event_type == "sources":

                sources = (
                    event.get(
                        "content",
                        [],
                    )
                    or []
                )

            # --------------------------------------------------
            # Metadata
            # --------------------------------------------------

            elif event_type == "metadata":

                value = event.get(
                    "content",
                    {},
                )

                if isinstance(
                    value,
                    dict,
                ):
                    message_metadata = value

            # --------------------------------------------------
            # Forward event
            # --------------------------------------------------

            yield event

        # ------------------------------------------------------
        # Save complete assistant response
        # ------------------------------------------------------

        await self._save_assistant_message(
            conversation_id=conversation_id,
            content=full_answer,
            sources=sources,
            message_metadata=message_metadata,
        )

        logger.debug(
            "Streaming response saved | "
            "conversation=%s | "
            "answer_length=%d | "
            "sources=%d",
            conversation_id,
            len(full_answer),
            len(sources),
        )

    # ==========================================================
    # Prepare Chat
    # ==========================================================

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

        logger.debug(
            "Preparing chat | conversation=%s user=%s",
            conversation_id,
            user_id,
        )

        # ------------------------------------------------------
        # Validate conversation
        # ------------------------------------------------------

        conversation = (
            await self.conversation_service.get_by_id(
                conversation_id=conversation_id,
                user_id=user_id,
            )
        )

        # ------------------------------------------------------
        # Update title
        # ------------------------------------------------------

        await self.conversation_service.update_title(
            conversation=conversation,
            question=question,
        )

        # ------------------------------------------------------
        # Save user message
        # ------------------------------------------------------

        await self.message_service.create_user_message(
            conversation_id=conversation_id,
            content=question,
        )

        # ------------------------------------------------------
        # Load history
        # ------------------------------------------------------

        history = await self.memory.get_history(
            conversation_id
        )

        logger.debug(
            "Chat prepared | "
            "conversation=%s | "
            "history_messages=%d",
            conversation_id,
            len(history),
        )

        return history

    # ==========================================================
    # Source Serialization
    # ==========================================================

    @staticmethod
    def _serialize_sources(
        sources,
    ):
        """
        Convert source objects into serializable dictionaries.
        """

        if not sources:
            return []

        return [
            source.model_dump()
            if hasattr(
                source,
                "model_dump",
            )
            else source
            for source in sources
        ]

    # ==========================================================
    # Save Assistant Message
    # ==========================================================

    async def _save_assistant_message(
        self,
        *,
        conversation_id: str,
        content: str,
        sources,
        message_metadata: dict | None = None,
    ) -> None:
        """
        Save the generated assistant response.
        """

        try:

            serialized_sources = (
                self._serialize_sources(
                    sources
                )
            )

            await self.message_service.create_assistant_message(
                conversation_id=conversation_id,
                content=content,
                sources=serialized_sources,
                message_metadata=message_metadata,
            )

        except Exception as exc:

            logger.exception(
                "Failed to save assistant message: %s",
                exc,
            )