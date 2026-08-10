from __future__ import annotations

from typing import Any, TypedDict


class GraphState(TypedDict):
    """
    Generic shared state passed between LangGraph nodes.

    The graph does not know which knowledge sources are available.
    Source-specific retrieval is completed before generation.

    The same state contract therefore works for current and future
    capabilities.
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
    # Retrieved Evidence
    # ======================================================

    context: str

    sources: list

    # Generic retrieval metadata/evidence information.
    #
    # This can contain structured information about the retrieved
    # evidence without requiring the graph to know the source type.
    evidence: list[dict[str, Any]]

    # Indicates whether useful evidence was supplied.
    #
    # This replaces source-specific fields such as:
    #     documents_found
    #     web_search
    #
    evidence_available: bool

    # ======================================================
    # Generation
    # ======================================================

    answer: str

    usage: dict[str, Any]

    # ======================================================
    # Execution Metadata
    # ======================================================

    metadata: dict[str, Any]

    confidence: float

    execution_time: float