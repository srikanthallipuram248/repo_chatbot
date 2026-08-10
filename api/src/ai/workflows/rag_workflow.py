from __future__ import annotations

import logging
from typing import Any

from sqlalchemy.orm import Session

from src.ai.prompts.prompt_builder import PromptBuilder
from src.ai.providers.provider_factory import ProviderFactory
from src.ai.tools.document_search_tool import DocumentSearchTool
from src.core.config import settings

logger = logging.getLogger(__name__)


class RAGWorkflow:
    """
    Backward-compatible RAG workflow facade.

    Retrieval is delegated to DocumentSearchTool, which is the canonical
    generic retrieval capability. Generation remains provider-independent.

    This workflow intentionally contains no question-specific routing,
    source-specific branching, or hardcoded knowledge assumptions.
    """

    def __init__(
        self,
        db: Session,
        *,
        search_tool: DocumentSearchTool | None = None,
        prompt_builder: PromptBuilder | None = None,
    ) -> None:
        self.search_tool = (
            search_tool
            or DocumentSearchTool(db)
        )
        self.prompt_builder = (
            prompt_builder
            or PromptBuilder()
        )

    async def run(
        self,
        *,
        question: str,
        history: list | None = None,
        user_id: int | None = None,
        document_ids: list[int] | None = None,
        repository_id: str | None = None,
        knowledge_type: str | list[str] | None = None,
        filename: str | None = None,
        filters: dict[str, Any] | None = None,
        provider: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:
        """
        Execute the canonical retrieval + generation flow.
        """

        question = (question or "").strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        retrieval = await self.search_tool.execute(
            query=question,
            document_ids=document_ids,
            repository_id=repository_id,
            knowledge_type=knowledge_type,
            filename=filename,
            filters=filters,
        )

        context = str(
            retrieval.get("context") or ""
        ).strip()

        sources = retrieval.get("sources") or []

        if not context:
            return {
                "answer": "",
                "sources": sources,
                "documents": retrieval.get("documents") or [],
                "documents_found": False,
                "statistics": retrieval.get("statistics") or {},
            }

        prompt = self.prompt_builder.build(
            question=question,
            context=context,
            history=history,
            metadata={
                "user_id": user_id,
                "retrieval": retrieval.get("statistics") or {},
            },
        )

        ai_provider = ProviderFactory.get_provider(
            provider or settings.ai.DEFAULT_PROVIDER,
        )

        result = await ai_provider.generate(
            messages=prompt["messages"],
            model=model or settings.ai.GROQ_MODEL,
            temperature=(
                temperature
                if temperature is not None
                else 0.2
            ),
            max_tokens=(
                max_tokens
                if max_tokens is not None
                else 2048
            ),
        )

        answer = (
            result
            if isinstance(result, str)
            else str(
                result.get("answer") or ""
            )
        )

        return {
            "answer": answer.strip(),
            "sources": sources,
            "documents": retrieval.get("documents") or [],
            "documents_found": bool(context),
            "statistics": retrieval.get("statistics") or {},
        }

    async def stream(
        self,
        *,
        question: str,
        history: list | None = None,
        user_id: int | None = None,
        document_ids: list[int] | None = None,
        repository_id: str | None = None,
        knowledge_type: str | list[str] | None = None,
        filename: str | None = None,
        filters: dict[str, Any] | None = None,
        provider: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ):
        """
        Streaming-compatible facade.

        Retrieval happens once, then provider streaming emits generation
        events. If a provider does not expose streaming, the final answer
        is emitted as one token event.
        """

        question = (question or "").strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        retrieval = await self.search_tool.execute(
            query=question,
            document_ids=document_ids,
            repository_id=repository_id,
            knowledge_type=knowledge_type,
            filename=filename,
            filters=filters,
        )

        context = str(
            retrieval.get("context") or ""
        ).strip()

        sources = retrieval.get("sources") or []

        if not context:
            yield {
                "type": "sources",
                "content": sources,
            }
            yield {
                "type": "metadata",
                "content": {
                    "documents_found": False,
                    "statistics": retrieval.get("statistics") or {},
                },
            }
            yield {
                "type": "done",
                "content": None,
            }
            return

        prompt = self.prompt_builder.build(
            question=question,
            context=context,
            history=history,
            metadata={
                "user_id": user_id,
                "retrieval": retrieval.get("statistics") or {},
            },
        )

        ai_provider = ProviderFactory.get_provider(
            provider or settings.ai.DEFAULT_PROVIDER,
        )

        common_kwargs = {
            "messages": prompt["messages"],
            "model": model or settings.ai.GROQ_MODEL,
            "temperature": (
                temperature
                if temperature is not None
                else 0.2
            ),
            "max_tokens": (
                max_tokens
                if max_tokens is not None
                else 2048
            ),
        }

        stream_method = getattr(
            ai_provider,
            "stream",
            None,
        )

        if callable(stream_method):
            async for token in stream_method(
                **common_kwargs
            ):
                yield {
                    "type": "token",
                    "content": token,
                }
        else:
            result = await ai_provider.generate(
                **common_kwargs
            )

            answer = (
                result
                if isinstance(result, str)
                else str(
                    result.get("answer") or ""
                )
            )

            if answer:
                yield {
                    "type": "token",
                    "content": answer,
                }

        yield {
            "type": "sources",
            "content": sources,
        }

        yield {
            "type": "metadata",
            "content": {
                "documents_found": True,
                "statistics": retrieval.get("statistics") or {},
            },
        }

        yield {
            "type": "done",
            "content": None,
        }