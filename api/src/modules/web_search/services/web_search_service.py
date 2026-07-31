"""
Web Search Service

Responsible for coordinating web search operations.
The service is provider-agnostic and delegates the actual
search implementation to the configured provider.
"""

import logging

from src.core.config import settings
from src.modules.web_search.providers.provider_factory import (
    WebSearchProviderFactory,
)
from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.schemas.web_search_response import (
    WebSearchResponse,
)

logger = logging.getLogger(__name__)


class WebSearchService:
    """
    Service responsible for executing web searches.
    """

    def __init__(self) -> None:
        self._provider = WebSearchProviderFactory.create_provider()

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

        try:
            logger.info(
                "Executing web search using provider '%s' for query: %s",
                self._provider.provider_name,
                request.query,
            )

            return await self._provider.search(request)

        except Exception as exc:
            logger.exception(
                "Web search failed: %s",
                exc,
            )

            return WebSearchResponse(
                provider=self._provider.provider_name,
                query=request.query,
                answer=None,
                results=[],
                success=False,
                error=str(exc),
            )