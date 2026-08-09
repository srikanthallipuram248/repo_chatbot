"""
Web Search Provider Factory.

Creates and caches the configured web-search provider.

The factory is responsible only for provider selection
and lifecycle management.

It does not:
    - inspect user questions
    - classify intent
    - perform searches
    - generate answers
"""

from __future__ import annotations

from typing import ClassVar

from src.core.config import settings
from src.core.logging import get_logger

from src.modules.web_search.providers.base_provider import (
    BaseWebSearchProvider,
)
from src.modules.web_search.providers.tavily_provider import (
    TavilyProvider,
)


logger = get_logger(__name__)


class WebSearchProviderFactory:
    """
    Factory responsible for creating and caching Web search
    providers.

    Providers are selected through application configuration.

    Current supported providers:
        - tavily

    Future providers can be registered without changing
    WebSearchService.
    """

    _provider_classes: ClassVar[
        dict[str, type[BaseWebSearchProvider]]
    ] = {
        "tavily": TavilyProvider,
    }

    _providers: ClassVar[
        dict[str, BaseWebSearchProvider]
    ] = {}

    # ==========================================================
    # CREATE / GET PROVIDER
    # ==========================================================

    @classmethod
    def create_provider(
        cls,
        provider: str | None = None,
    ) -> BaseWebSearchProvider:
        """
        Return the configured Web search provider.

        If `provider` is not explicitly supplied, the factory
        reads the configured provider from application settings.

        Supported configuration examples:

            settings.web_search.PROVIDER
            settings.web_search.WEB_SEARCH_PROVIDER

        The settings resolver below keeps the factory compatible
        with either configuration naming convention.
        """

        provider_name = cls._resolve_provider_name(
            provider
        )

        # ------------------------------------------------------
        # Return cached provider
        # ------------------------------------------------------

        if provider_name in cls._providers:

            return cls._providers[
                provider_name
            ]

        # ------------------------------------------------------
        # Validate provider
        # ------------------------------------------------------

        provider_class = (
            cls._provider_classes.get(
                provider_name
            )
        )

        if provider_class is None:

            supported = ", ".join(
                sorted(
                    cls._provider_classes.keys()
                )
            )

            logger.error(
                "Unsupported Web search provider | "
                "requested=%s | supported=%s",
                provider_name,
                supported,
            )

            raise ValueError(
                "Unsupported web search provider: "
                f"{provider_name}. "
                f"Supported providers: {supported}"
            )

        # ------------------------------------------------------
        # Initialize
        # ------------------------------------------------------

        logger.info(
            "Initializing Web search provider: %s",
            provider_name,
        )

        provider_instance = provider_class()

        cls._providers[
            provider_name
        ] = provider_instance

        return provider_instance

    # ==========================================================
    # PROVIDER NAME
    # ==========================================================

    @classmethod
    def _resolve_provider_name(
        cls,
        provider: str | None,
    ) -> str:
        """
        Resolve the provider name.

        Priority:

            explicit provider
                ↓
            settings.web_search.PROVIDER
                ↓
            settings.web_search.WEB_SEARCH_PROVIDER
                ↓
            tavily

        The final fallback exists only so the application
        remains backwards compatible if Web-search configuration
        has not yet been added.
        """

        if provider:

            return provider.strip().lower()

        web_settings = getattr(
            settings,
            "web_search",
            None,
        )

        if web_settings is not None:

            configured_provider = (
                getattr(
                    web_settings,
                    "PROVIDER",
                    None,
                )
                or getattr(
                    web_settings,
                    "WEB_SEARCH_PROVIDER",
                    None,
                )
            )

            if configured_provider:

                return str(
                    configured_provider
                ).strip().lower()

        # ------------------------------------------------------
        # Backward-compatible default
        # ------------------------------------------------------

        return "tavily"

    # ==========================================================
    # REGISTER PROVIDER
    # ==========================================================

    @classmethod
    def register_provider(
        cls,
        name: str,
        provider: type[BaseWebSearchProvider],
    ) -> None:
        """
        Register a Web search provider dynamically.

        Example:

            WebSearchProviderFactory.register_provider(
                "my_provider",
                MyWebSearchProvider,
            )
        """

        provider_name = (
            name.strip().lower()
        )

        if not provider_name:

            raise ValueError(
                "Web search provider name cannot be empty."
            )

        cls._provider_classes[
            provider_name
        ] = provider

        logger.info(
            "Registered Web search provider: %s",
            provider_name,
        )

    # ==========================================================
    # REMOVE CACHED INSTANCE
    # ==========================================================

    @classmethod
    def clear_provider_cache(
        cls,
    ) -> None:
        """
        Clear cached Web search provider instances.

        Useful for:
            - tests
            - configuration reloads
            - provider switching
        """

        cls._providers.clear()

        logger.info(
            "Web search provider cache cleared."
        )

    # ==========================================================
    # CLEAR EVERYTHING
    # ==========================================================

    @classmethod
    def clear_all(
        cls,
    ) -> None:
        """
        Clear cached provider instances.

        Registered provider classes remain available.
        """

        cls._providers.clear()

        logger.info(
            "Web search provider instances cleared."
        )

    # ==========================================================
    # INSPECTION
    # ==========================================================

    @classmethod
    def supported_providers(
        cls,
    ) -> tuple[str, ...]:
        """
        Return registered provider names.
        """

        return tuple(
            sorted(
                cls._provider_classes.keys()
            )
        )

    @classmethod
    def is_supported(
        cls,
        provider: str,
    ) -> bool:
        """
        Check whether a provider is registered.
        """

        return (
            provider.strip().lower()
            in cls._provider_classes
        )