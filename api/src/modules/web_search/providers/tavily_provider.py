"""
Tavily Web Search Provider

Implements the BaseWebSearchProvider using the
official Tavily Python SDK.
"""

from tavily import AsyncTavilyClient

from src.core.config import settings
from src.modules.web_search.providers.base_provider import (
    BaseWebSearchProvider,
)
from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.schemas.web_search_response import (
    SearchResult,
    WebSearchResponse,
)


class TavilyProvider(BaseWebSearchProvider):
    """
    Tavily web search implementation.
    """

    def __init__(self) -> None:
        self._client = AsyncTavilyClient(
            api_key=settings.ai.TAVILY_API_KEY,
        )

    @property
    def provider_name(self) -> str:
        return "tavily"

    async def search(
        self,
        request: WebSearchRequest,
    ) -> WebSearchResponse:

        response = await self._client.search(
            query=request.query,
            search_depth=request.search_depth,
            max_results=request.max_results,
            include_answer=request.include_answer,
            include_raw_content=request.include_raw_content,
            include_images=request.include_images,
        )

        results = [
            SearchResult(
                title=item.get("title", ""),
                url=item.get("url", ""),
                content=item.get("content", ""),
                score=item.get("score"),
            )
            for item in response.get("results", [])
        ]

        return WebSearchResponse(
            provider=self.provider_name,
            query=request.query,
            answer=response.get("answer"),
            results=results,
            success=True,
        )