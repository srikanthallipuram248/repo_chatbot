import time

from src.ai.langgraph.state import GraphState
from src.ai.tools.document_search_tool import (
    DocumentSearchTool,
)
from src.core.logging import get_logger

logger = get_logger(__name__)


class RetrievalNode:
    """
    Retrieval Node

    Responsibilities
    ----------------
    1. Search the enterprise knowledge base.
    2. Build retrieval context.
    3. Store retrieved document sources.
    4. Collect retrieval metadata.
    """

    _tool = DocumentSearchTool()

    def __init__(self):
        self.tool = self._tool

    async def __call__(
        self,
        state: GraphState,
    ) -> GraphState:

        question = state.get("question", "").strip()

        if not question:
            logger.warning(
                "Retrieval skipped: empty question."
            )
            return state

        logger.info(
            "Starting document retrieval."
        )

        start_time = time.perf_counter()

        try:

            result = await self.tool.execute(
                query=question,
                document_ids=state.get("document_ids"),
            )

        except Exception:

            logger.exception(
                "Document retrieval failed."
            )

            raise

        retrieval_time = (
            time.perf_counter() - start_time
        )

        logger.info(
            "Document retrieval completed in %.2f ms",
            retrieval_time * 1000,
        )

        # -------------------------------------------------
        # Update State
        # -------------------------------------------------

        state["context"] = result.get(
            "context",
            "",
        )

        state["sources"] = result.get(
            "sources",
            [],
        )

        documents = result.get(
            "documents",
            [],
        )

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

        metadata["retrieval_time"] = round(
            retrieval_time,
            3,
        )

        metadata["retrieved_documents"] = len(
            documents
        )

        metadata["documents_found"] = bool(
            documents
        )

        state["metadata"] = metadata

        return state