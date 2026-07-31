"""
Web Search Request Schema

Represents a standardized request that can be used by any
web search provider (Tavily, Brave, Bing, SerpAPI, etc.).
"""

from pydantic import BaseModel, Field


class WebSearchRequest(BaseModel):
    """
    Standard web search request.
    """

    query: str = Field(
        ...,
        description="User search query.",
        min_length=1,
    )

    max_results: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of search results.",
    )

    search_depth: str = Field(
        default="basic",
        description="Search depth (basic or advanced).",
    )

    include_answer: bool = Field(
        default=True,
        description="Include AI-generated answer if supported.",
    )

    include_raw_content: bool = Field(
        default=False,
        description="Include raw page content.",
    )

    include_images: bool = Field(
        default=False,
        description="Include image search results.",
    )