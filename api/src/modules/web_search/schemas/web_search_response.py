"""
Web Search Response Schema.

Defines the provider-independent response contract used by
the AI/retrieval layer.

Provider-specific response structures must be normalized into
these models before reaching the rest of the application.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SearchResult(BaseModel):
    """
    Normalized Web search result.

    This object represents one external source that can later
    be converted into the application's ChatSource format.
    """

    # ==========================================================
    # SOURCE IDENTITY
    # ==========================================================

    title: str = Field(
        default="",
        description="Search result title.",
    )

    url: str = Field(
        default="",
        description="Canonical source URL.",
    )

    # ==========================================================
    # CONTENT
    # ==========================================================

    content: str = Field(
        default="",
        description=(
            "Extracted page content or provider snippet."
        ),
    )

    # ==========================================================
    # RELEVANCE
    # ==========================================================

    score: float | None = Field(
        default=None,
        description=(
            "Provider relevance score when available."
        ),
    )

    # ==========================================================
    # OPTIONAL METADATA
    # ==========================================================

    raw_content: str | None = Field(
        default=None,
        description=(
            "Raw page content when requested and supported."
        ),
    )

    published_date: str | None = Field(
        default=None,
        description=(
            "Publication date when provided by the search provider."
        ),
    )

    source_domain: str | None = Field(
        default=None,
        description=(
            "Domain extracted from the source URL."
        ),
    )

    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Provider-neutral additional source metadata."
        ),
    )


class WebSearchResponse(BaseModel):
    """
    Standardized Web search response.

    This is the only response contract that the rest of the
    application needs to understand.

    Provider-specific fields should be stored inside
    SearchResult.metadata when they are useful but are not
    part of the common contract.
    """

    # ==========================================================
    # PROVIDER
    # ==========================================================

    provider: str = Field(
        description="Name of the Web search provider.",
    )

    # ==========================================================
    # QUERY
    # ==========================================================

    query: str = Field(
        description="Normalized search query.",
    )

    # ==========================================================
    # PROVIDER ANSWER
    # ==========================================================

    answer: str | None = Field(
        default=None,
        description=(
            "Provider-generated answer when available."
        ),
    )

    # ==========================================================
    # RESULTS
    # ==========================================================

    results: list[SearchResult] = Field(
        default_factory=list,
        description=(
            "Normalized external Web search results."
        ),
    )

    # ==========================================================
    # STATUS
    # ==========================================================

    success: bool = Field(
        default=True,
        description=(
            "Whether the Web search request completed "
            "successfully."
        ),
    )

    # ==========================================================
    # ERROR
    # ==========================================================

    error: str | None = Field(
        default=None,
        description=(
            "Error message when the Web search failed."
        ),
    )

    # ==========================================================
    # METADATA
    # ==========================================================

    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Provider-neutral Web search metadata."
        ),
    )