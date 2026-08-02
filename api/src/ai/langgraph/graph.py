from langgraph.graph import (
    END,
    START,
    StateGraph,
)

from src.ai.langgraph.nodes.generation_node import (
    GenerationNode,
)
from src.ai.langgraph.state import GraphState
from src.core.config import settings


class ChatGraph:
    """
    Enterprise Chat Graph

    Flow

        User Question
              │
              ▼
        Generation Node
              │
              ▼
            Response
    """

    _compiled_graph = None

    def __init__(self):

        if ChatGraph._compiled_graph is None:

            graph = StateGraph(GraphState)

            graph.add_node(
                "generate",
                GenerationNode(),
            )

            graph.add_edge(
                START,
                "generate",
            )

            graph.add_edge(
                "generate",
                END,
            )

            ChatGraph._compiled_graph = graph.compile()

        self.graph = ChatGraph._compiled_graph

    # ==========================================================
    # Normal Chat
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
        metadata: dict | None = None,
        web_search: bool = False,
    ):

        question = question.strip()

        if not question:
            raise ValueError(
                "Question cannot be empty."
            )

        state: GraphState = {
            "documents_found": bool(context),
            "question": question,
            "history": history or [],

            # AI Configuration
            "provider": provider or settings.ai.DEFAULT_PROVIDER,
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
            "ai_enabled": ai_enabled,

            # Retrieved Context
            "context": context,
            "sources": sources or [],
            "document_ids": None,

            # Web Search
            "web_search": web_search,

            # Generation
            "answer": "",
            "usage": {},

            # Metadata
            "metadata": metadata or {},
            "confidence": 0.0,
            "execution_time": 0.0,
        }

        return await self.graph.ainvoke(state)

    # ==========================================================
    # Streaming Chat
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
        web_search: bool = False,
        metadata: dict | None = None,
    ):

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

        # Temporary streaming.
        # Later this will stream directly from the LLM.

        for word in result["answer"].split():
            yield {
                "type": "token",
                "content": word + " ",
            }

        yield {
            "type": "sources",
            "content": result["sources"],
        }

        yield {
            "type": "metadata",
            "content": result.get(
                "metadata",
                {},
            ),
        }

        yield {
            "type": "done",
            "content": None,
        }