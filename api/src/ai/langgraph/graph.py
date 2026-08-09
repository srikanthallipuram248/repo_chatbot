from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from src.ai.langgraph.nodes.generation_node import GenerationNode
from src.ai.langgraph.state import GraphState
from src.core.config import settings


class ChatGraph:
    """
    Generic generation graph.

    Responsibilities:
    - Receive the already-prepared AI context.
    - Generate the final answer.
    - Keep generation independent from knowledge sources.

    Knowledge retrieval, workspace operations, repositories,
    databases, files, media, and web search are handled by AIEngine
    and its services before this graph runs.
    """

    _compiled_graph = None

    def __init__(self) -> None:
        if ChatGraph._compiled_graph is None:
            graph = StateGraph(GraphState)

            graph.add_node(
                "generate",
                GenerationNode(),
            )

            graph.add_edge(START, "generate")
            graph.add_edge("generate", END)

            ChatGraph._compiled_graph = graph.compile()

        self.graph = ChatGraph._compiled_graph

    # ==========================================================
    # Run
    # ==========================================================

    async def run(
        self,
        *,
        question: str,
        history: list | None = None,
        provider: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        ai_enabled: bool = True,
        context: str = "",
        sources: list | None = None,
        metadata: dict[str, Any] | None = None,
        web_search: bool = False,
    ) -> dict[str, Any]:

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        state: GraphState = {
            "question": question,
            "history": history or [],

            "provider": (
                provider
                or settings.ai.DEFAULT_PROVIDER
            ),

            "model": (
                model
                or settings.ai.GROQ_MODEL
            ),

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

            "ai_enabled": ai_enabled,

            "context": context,
            "sources": sources or [],

            "document_ids": None,

            "web_search": web_search,

            "answer": "",
            "usage": {},

            "metadata": metadata or {},
            "confidence": 0.0,
            "execution_time": 0.0,

            "documents_found": bool(context.strip()),
        }

        return await self.graph.ainvoke(state)

    # ==========================================================
    # Streaming
    # ==========================================================

    async def stream(
        self,
        *,
        question: str,
        history: list | None = None,
        provider: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        ai_enabled: bool = True,
        context: str = "",
        sources: list | None = None,
        metadata: dict[str, Any] | None = None,
        web_search: bool = False,
    ):
        """
        Execute the graph and expose the result using the
        application's streaming event format.

        Generation can later be changed to true token streaming
        without changing the AIEngine contract.
        """

        result = await self.run(
            question=question,
            history=history,
            provider=provider,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            ai_enabled=ai_enabled,
            context=context,
            sources=sources,
            metadata=metadata,
            web_search=web_search,
        )

        yield {
            "type": "token",
            "content": result.get("answer", ""),
        }

        yield {
            "type": "sources",
            "content": result.get("sources", []),
        }

        yield {
            "type": "metadata",
            "content": result.get("metadata", {}),
        }

        yield {
            "type": "done",
            "content": None,
        }