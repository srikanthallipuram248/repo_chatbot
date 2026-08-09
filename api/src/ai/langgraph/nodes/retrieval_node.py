from __future__ import annotations

import time
from typing import Any

from src.ai.langgraph.state import GraphState
from src.ai.retrieval.context_builder import ContextBuilder
from src.ai.retrieval.retrieval_service import RetrievalService
from src.core.logging import get_logger

logger = get_logger(__name__)


class RetrievalNode:
    """
    Thin LangGraph adapter for enterprise retrieval.

    Retrieval logic lives in RetrievalService.
    This node only:
        1. calls RetrievalService
        2. converts the result into GraphState
    """

    def __init__(
        self,
        retrieval_service: RetrievalService,
        context_builder: ContextBuilder | None = None,
    ) -> None:
        self.retrieval_service = retrieval_service
        self.context_builder = (
            context_builder or ContextBuilder()
        )

    async def __call__(
        self,
        state: GraphState,
    ) -> GraphState:

        question = (
            str(state.get("question") or "")
            .strip()
        )

        if not question:
            logger.warning(
                "Retrieval skipped: empty question."
            )
            return state

        user_id = state.get("user_id")

        conversation_id = state.get(
            "conversation_id"
        )

        if user_id is None:
            raise ValueError(
                "Retrieval requires user_id."
            )

        if not conversation_id:
            raise ValueError(
                "Retrieval requires conversation_id."
            )

        started = time.perf_counter()

        try:
            result = await self.retrieval_service.retrieve(
                question=question,
                intent=state.get("intent"),
                user_id=user_id,
                conversation_id=conversation_id,
                document_ids=state.get(
                    "document_ids"
                ),
                repository_id=state.get(
                    "repository_id"
                ),
            )

            documents = getattr(
                result,
                "documents",
                [],
            )

            context = "\n\n".join(
                result.context
            )

            sources = result.sources

            elapsed = (
                time.perf_counter() - started
            )

            metadata = dict(
                state.get("metadata") or {}
            )

            metadata.update(
                {
                    "retrieval_time": round(
                        elapsed,
                        3,
                    ),
                    "documents_found": bool(
                        result.context
                    ),
                    "retrieved_documents": len(
                        result.context
                    ),
                    "source_count": len(
                        sources
                    ),
                    "retrieval": result.metadata,
                }
            )

            state["context"] = context
            state["sources"] = sources
            state["documents_found"] = bool(
                result.context
            )
            state["metadata"] = metadata

            return state

        except Exception:
            logger.exception(
                "Enterprise retrieval failed."
            )
            raise