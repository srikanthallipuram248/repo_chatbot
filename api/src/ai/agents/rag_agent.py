from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from src.ai.prompts.prompt_builder import PromptBuilder
from src.ai.providers.provider_factory import ProviderFactory
from src.ai.tools.document_search_tool import DocumentSearchTool


class RAGAgent:
    """
    Generic Retrieval-Augmented Generation agent.

    The agent is deliberately repository-agnostic:
    - no repository names are hardcoded
    - no questions are hardcoded
    - repository_id is supplied dynamically by the caller
    - repository/document/drive knowledge can use the same retrieval tool
    - the LLM only receives retrieved evidence when evidence exists

    The caller should pass the current repository_id when the conversation
    is operating against a repository.
    """

    @property
    def name(self) -> str:
        return "rag_agent"

    def __init__(
        self,
        db: Session | None = None,
        *,
        search_tool: DocumentSearchTool | None = None,
    ) -> None:
        """
        Create the RAG agent.

        `search_tool` can be injected by an existing application/service,
        which preserves dependency-injection compatibility.

        If no search tool is injected, `db` is required because the current
        DocumentSearchTool performs database-backed hybrid retrieval.
        """

        if search_tool is not None:
            self.search_tool = search_tool
        elif db is not None:
            self.search_tool = DocumentSearchTool(db)
        else:
            self.search_tool = None

        self.prompt_builder = PromptBuilder()
        self.provider = ProviderFactory.get_provider()

    async def run(
        self,
        *,
        question: str,
        history: list | None = None,
        repository_id: str | None = None,
        document_ids: list[int] | None = None,
        knowledge_type: str | list[str] | None = None,
        filename: str | None = None,
        limit: int = 50,
        top_k: int = 8,
    ) -> dict[str, Any]:
        """
        Retrieve relevant knowledge and generate an answer.

        `repository_id` is optional so the same RAG agent continues to work
        for normal documents, Google Drive, OCR/image knowledge, etc.

        When repository_id is supplied, DocumentSearchTool forwards it into
        the retrieval layer so results are scoped to that repository.
        """

        question = (question or "").strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        if self.search_tool is None:
            raise RuntimeError(
                "RAGAgent requires a database-backed DocumentSearchTool. "
                "Inject search_tool or initialize RAGAgent with db."
            )

        # ---------------------------------------------------------
        # Retrieve dynamic knowledge
        # ---------------------------------------------------------

        search_result = await self.search_tool.execute(
            query=question,
            document_ids=document_ids,
            repository_id=repository_id,
            knowledge_type=knowledge_type,
            filename=filename,
            limit=limit,
            top_k=top_k,
        )

        context = str(
            search_result.get("context") or ""
        ).strip()

        sources = search_result.get("sources") or []
        documents = search_result.get("documents") or []
        documents_found = bool(
            search_result.get("documents_found")
            and context
        )

        # ---------------------------------------------------------
        # Build generation prompt
        # ---------------------------------------------------------

        prompt = self.prompt_builder.build(
            question=question,
            context=context,
            history=history,
        )

        # ---------------------------------------------------------
        # Generate answer
        # ---------------------------------------------------------

        answer = await self.provider.generate(
            messages=prompt["messages"],
        )

        return {
            "answer": answer,
            "sources": sources,
            "documents": documents,
            "documents_found": documents_found,
            "statistics": search_result.get(
                "statistics",
                {},
            ),
            "repository_id": repository_id,
            "knowledge_type": knowledge_type,
        }