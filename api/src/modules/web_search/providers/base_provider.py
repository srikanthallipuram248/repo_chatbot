"""
Base Web Search Provider

Defines the interface that every web search provider
(Tavily, Brave, Bing, SerpAPI, etc.) must implement.
"""

from abc import ABC, abstractmethod

from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.schemas.web_search_response import (
    WebSearchResponse,
)


class BaseWebSearchProvider(ABC):
    """
    Abstract base class for web search providers.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """
        Returns the provider name.

        Example:
            tavily
            brave
            serpapi
        """
        ...

    @abstractmethod
    async def search(
        self,
        request: WebSearchRequest,
    ) -> WebSearchResponse:
        """
        Execute a web search.

        Args:
            request: Standardized web search request.

        Returns:
            Standardized web search response.
        """
        ...