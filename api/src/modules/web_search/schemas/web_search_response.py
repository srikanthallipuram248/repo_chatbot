"""
Web Search Response Schema

Standardized response returned by all web search providers.
"""

from pydantic import BaseModel, Field


class SearchResult(BaseModel):
    """
    Represents a single search result.
    """

    title: str = Field(
        description="Search result title."
    )

    url: str = Field(
        description="Source URL."
    )

    content: str = Field(
        default="",
        description="Extracted content or snippet."
    )

    score: float | None = Field(
        default=None,
        description="Provider relevance score."
    )


class WebSearchResponse(BaseModel):
    """
    Standardized web search response.
    """

    provider: str = Field(
        description="Web search provider."
    )

    query: str = Field(
        description="Original search query."
    )

    answer: str | None = Field(
        default=None,
        description="AI-generated answer from the provider."
    )

    results: list[SearchResult] = Field(
        default_factory=list,
        description="Search results."
    )

    success: bool = Field(
        default=True,
        description="Whether the search completed successfully."
    )

    error: str | None = Field(
        default=None,
        description="Error message if search failed."
    )