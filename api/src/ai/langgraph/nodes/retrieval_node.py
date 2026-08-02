from __future__ import annotations

import time

from src.ai.langgraph.state import GraphState
from src.ai.tools.document_search_tool import (
    DocumentSearchTool,
)
from src.core.logging import get_logger

logger = get_logger(__name__)


class RetrievalNode:
    """
    Enterprise Retrieval Node.

    Responsibilities
    ----------------
    1. Retrieve relevant enterprise knowledge.
    2. Build retrieval context.
    3. Store retrieved sources.
    4. Collect retrieval metadata.
    """

    _tool = DocumentSearchTool()

    def __init__(self):
        self.tool = self._tool

    async def __call__(
        self,
        state: GraphState,
    ) -> GraphState:

        question = (
            state.get("question", "")
            .strip()
        )

        if not question:

            logger.warning(
                "Retrieval skipped: empty question."
            )

            return state

        logger.info(
            "Starting document retrieval."
        )

        started = time.perf_counter()

        try:

            result = await self.tool.execute(
                query=question,
                document_ids=state.get(
                    "document_ids",
                ),
            )

        except Exception:

            logger.exception(
                "Document retrieval failed."
            )

            raise

        retrieval_time = (
            time.perf_counter() - started
        )

        # -------------------------------------------------
        # Extract Results
        # -------------------------------------------------

        context = result.get(
            "context",
            "",
        )

        sources = result.get(
            "sources",
            [],
        )

        documents = result.get(
            "documents",
            [],
        )

        statistics = result.get(
            "statistics",
            {},
        )

        # -------------------------------------------------
        # Logging
        # -------------------------------------------------

        logger.info(
            (
                "Retrieval completed | "
                "documents=%d "
                "sources=%d "
                "context=%d chars "
                "time=%.2f ms"
            ),
            len(documents),
            len(sources),
            len(context),
            retrieval_time * 1000,
        )

        # -------------------------------------------------
        # Update Graph State
        # -------------------------------------------------

        state["context"] = context

        state["sources"] = sources

        state["documents_found"] = bool(
            documents
        )

        # -------------------------------------------------
        # Metadata
        # -------------------------------------------------

        metadata = state.get(
            "metadata",
            {},
        )

        metadata.update(
            {
                "retrieval_time": round(
                    retrieval_time,
                    3,
                ),
                "retrieved_documents": len(
                    documents,
                ),
                "documents_found": bool(
                    documents,
                ),
                "context_characters": len(
                    context,
                ),
                "source_count": len(
                    sources,
                ),
                "retrieval_statistics": statistics,
            }
        )

        state["metadata"] = metadata

        return state