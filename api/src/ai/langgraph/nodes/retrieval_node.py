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
    Thin LangGraph adapter around RetrievalService.

    RetrievalService owns retrieval and capability execution.
    ContextBuilder owns conversion of structured evidence into
    bounded LLM context.

    This node contains no source-specific or question-specific logic.
    """

    def __init__(
        self,
        retrieval_service: RetrievalService,
        context_builder: ContextBuilder | None = None,
    ) -> None:
        self.retrieval_service = retrieval_service
        self.context_builder = context_builder or ContextBuilder()

    async def __call__(
        self,
        state: GraphState,
    ) -> GraphState:
        question = str(
            state.get("question") or ""
        ).strip()

        if not question:
            logger.warning(
                "Retrieval skipped: empty question."
            )
            return state

        user_id = state.get("user_id")
        conversation_id = state.get("conversation_id")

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
                document_ids=state.get("document_ids"),
                repository_id=state.get("repository_id"),
            )

            evidence = self._normalize_evidence(
                getattr(result, "documents", None)
            )

            built = self.context_builder.build(
                evidence,
            )

            elapsed = time.perf_counter() - started

            retrieval_metadata = getattr(
                result,
                "metadata",
                {},
            )

            metadata: dict[str, Any] = dict(
                state.get("metadata") or {}
            )

            metadata.update(
                {
                    "retrieval_time": round(elapsed, 3),
                    "evidence_available": bool(
                        built["context"].strip()
                    ),
                    "retrieved_evidence": len(evidence),
                    "source_count": len(
                        built["sources"]
                    ),
                    "context_statistics": built[
                        "statistics"
                    ],
                    "retrieval": (
                        retrieval_metadata
                        if isinstance(
                            retrieval_metadata,
                            dict,
                        )
                        else {}
                    ),
                }
            )

            state["context"] = built["context"]
            state["sources"] = built["sources"]
            state["evidence"] = evidence
            state["evidence_available"] = bool(
                built["context"].strip()
            )
            state["metadata"] = metadata

            return state

        except Exception:
            logger.exception(
                "Enterprise retrieval failed."
            )
            raise

    @staticmethod
    def _normalize_evidence(
        documents: Any,
    ) -> list[dict[str, Any]]:
        """
        Normalize structured retrieval evidence without assuming
        a particular source, connector, or model type.
        """

        if not documents:
            return []

        if not isinstance(documents, (list, tuple)):
            documents = [documents]

        normalized: list[dict[str, Any]] = []

        for item in documents:
            if isinstance(item, dict):
                normalized.append(item)
                continue

            model_dump = getattr(
                item,
                "model_dump",
                None,
            )

            if callable(model_dump):
                try:
                    value = model_dump()
                except Exception:
                    value = None

                if isinstance(value, dict):
                    normalized.append(value)
                    continue

            to_dict = getattr(
                item,
                "to_dict",
                None,
            )

            if callable(to_dict):
                try:
                    value = to_dict()
                except Exception:
                    value = None

                if isinstance(value, dict):
                    normalized.append(value)

        return normalized