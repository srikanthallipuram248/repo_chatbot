from typing import Any, Optional, TypedDict


class GraphState(TypedDict):
    """
    Shared state passed between LangGraph nodes.

    Each node can read and update this state.
    """

    # ======================================================
    # User Input
    # ======================================================

    question: str

    history: list

    # ======================================================
    # AI Configuration
    # ======================================================

    provider: str

    model: str

    temperature: float

    max_tokens: int

    ai_enabled: bool

    # ======================================================
    # Retrieval
    # ======================================================

    context: str

    sources: list

    document_ids: Optional[list[int]]

    documents_found: bool
    # Whether web search is enabled for this request.
    web_search: bool

    # ======================================================
    # Generation
    # ======================================================

    answer: str

    usage: dict[str, Any]

    # ======================================================
    # Future Enterprise Features
    # ======================================================

    metadata: dict[str, Any]

    confidence: float

    execution_time: float