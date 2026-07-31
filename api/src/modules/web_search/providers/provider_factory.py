"""
Web Search Provider Factory

Creates the configured web search provider.
"""

from src.modules.web_search.providers.base_provider import (
    BaseWebSearchProvider,
)
from src.modules.web_search.providers.tavily_provider import (
    TavilyProvider,
)


class WebSearchProviderFactory:
    """
    Factory responsible for creating web search providers.
    """

    @staticmethod
    def create_provider(
        provider: str = "tavily",
    ) -> BaseWebSearchProvider:
        """
        Returns the configured provider.

        Args:
            provider: Provider name.

        Returns:
            BaseWebSearchProvider
        """

        provider = provider.lower()

        if provider == "tavily":
            return TavilyProvider()

        raise ValueError(
            f"Unsupported web search provider: {provider}"
        )