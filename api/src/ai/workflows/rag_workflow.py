from __future__ import annotations

import logging

from src.ai.prompts.system_prompt import SYSTEM_PROMPT
from src.ai.prompts.prompt_builder import PromptBuilder

from src.ai.providers.provider_factory import ProviderFactory

from src.ai.retrieval.hybrid_search_service import (
    HybridSearchService,
)

from src.ai.retrieval.reranker_service import (
    RerankerService,
)

from src.ai.retrieval.context_builder import (
    ContextBuilder,
)

logger = logging.getLogger(__name__)

RETRIEVAL_LIMIT = 50
RERANK_TOP_K = 8


class RAGWorkflow:

    def __init__(self):

        self.hybrid_search = HybridSearchService()
        self.reranker = RerankerService()
        self.context_builder = ContextBuilder()
        self.prompt_builder = PromptBuilder()

    # ==========================================================
    # Normal Workflow
    # ==========================================================

    async def run(
        self,
        *,
        question: str,
        history: list | None = None,
    ) -> dict:

        logger.info("Starting RAG workflow")

        retrieved_chunks = self.hybrid_search.search(
            query=question,
            limit=RETRIEVAL_LIMIT,
        )

        if not retrieved_chunks:
            return {
                "answer": "",
                "sources": [],
            }

        reranked_chunks = self.reranker.rerank(
            query=question,
            documents=retrieved_chunks,
            top_k=RERANK_TOP_K,
        )

        context = self.context_builder.build(
            reranked_chunks,
        )

        provider = ProviderFactory.get_provider()

        prompt = self.prompt_builder.build(
            question=question,
            context=context["context"],
            history=history,
        )

        answer = await provider.generate(
            messages=prompt["messages"],
        )

        return {
            "answer": answer,
            "sources": context["sources"],
        }

    # ==========================================================
    # Streaming Workflow
    # ==========================================================

    async def stream(
        self,
        *,
        question: str,
        history: list | None = None,
    ):

        logger.info("Starting Streaming RAG Workflow")

        retrieved_chunks = self.hybrid_search.search(
            query=question,
            limit=RETRIEVAL_LIMIT,
        )

        reranked_chunks = self.reranker.rerank(
            query=question,
            documents=retrieved_chunks,
            top_k=RERANK_TOP_K,
        )

        context = self.context_builder.build(
            reranked_chunks,
        )

        provider = ProviderFactory.get_provider()

        prompt = self.prompt_builder.build(
            question=question,
            context=context["context"],
            history=history,
        )

        async for token in provider.stream(
            messages=prompt["messages"],
        ):
            yield {
                "type": "token",
                "content": token,
            }

        yield {
            "type": "sources",
            "content": context["sources"],
        }