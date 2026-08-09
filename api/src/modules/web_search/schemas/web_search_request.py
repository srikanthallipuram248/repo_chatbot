"""
Web Search Request Schema.

Defines the provider-independent contract used by the
Web Search Service and all Web Search providers.

The schema contains no provider-specific business logic.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class WebSearchRequest(BaseModel):
    """
    Standard Web search request.

    This contract can be consumed by providers such as:

        - Tavily
        - Brave
        - Bing
        - SerpAPI
        - future providers

    The WebSearchService is responsible for creating this
    request. Individual providers are responsible for mapping
    it to their own SDK/API.
    """

    # ==========================================================
    # QUERY
    # ==========================================================

    query: str = Field(
        ...,
        min_length=1,
        description="Normalized Web search query.",
    )

    # ==========================================================
    # RESULT CONTROL
    # ==========================================================

    max_results: int = Field(
        default=5,
        ge=1,
        le=20,
        description=(
            "Maximum number of Web search results "
            "requested from the provider."
        ),
    )

    # ==========================================================
    # SEARCH DEPTH
    # ==========================================================

    search_depth: Literal[
        "basic",
        "advanced",
    ] = Field(
        default="basic",
        description=(
            "Search depth supported by providers "
            "that expose this capability."
        ),
    )

    # ==========================================================
    # PROVIDER ANSWER
    # ==========================================================

    include_answer: bool = Field(
        default=True,
        description=(
            "Request a provider-generated answer when "
            "the configured provider supports it."
        ),
    )

    # ==========================================================
    # CONTENT
    # ==========================================================

    include_raw_content: bool = Field(
        default=False,
        description=(
            "Request raw page content when supported "
            "by the configured provider."
        ),
    )

    # ==========================================================
    # IMAGES
    # ==========================================================

    include_images: bool = Field(
        default=False,
        description=(
            "Request image results when supported "
            "by the configured provider."
        ),
    )