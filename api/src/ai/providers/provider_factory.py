"""
AI & OCR Provider Factory
"""

from __future__ import annotations

from typing import ClassVar

from src.ai.providers.base_ocr_provider import BaseOCRProvider
from src.ai.providers.base_provider import BaseProvider
from src.ai.providers.groq_provider import GroqProvider
from src.ai.providers.paddle_ocr_provider import PaddleOCRProvider

from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class ProviderFactory:
    """
    Factory responsible for creating and caching providers.

    Supports
    --------
    - AI Providers
    - OCR Providers

    Future
    ------
    - Embedding Providers
    - Reranker Providers
    """

    # ======================================================
    # AI Providers
    # ======================================================

    _provider_classes: ClassVar[dict[str, type[BaseProvider]]] = {
        "groq": GroqProvider,
        # "openai": OpenAIProvider,
        # "azure_openai": AzureOpenAIProvider,
        # "gemini": GeminiProvider,
        # "ollama": OllamaProvider,
    }

    _providers: ClassVar[dict[str, BaseProvider]] = {}

    @classmethod
    def get_provider(
        cls,
        provider: str | None = None,
    ) -> BaseProvider:
        """
        Return a cached AI provider instance.
        """

        provider_name = (
            provider or settings.ai.DEFAULT_PROVIDER
        ).strip().lower()

        if provider_name not in cls._provider_classes:

            logger.error(
                "Unsupported AI provider requested: %s",
                provider_name,
            )

            raise ValueError(
                f"Unsupported AI provider: {provider_name}"
            )

        if provider_name not in cls._providers:

            logger.info(
                "Initializing AI provider: %s",
                provider_name,
            )

            provider_class = cls._provider_classes[
                provider_name
            ]

            cls._providers[
                provider_name
            ] = provider_class()

        return cls._providers[provider_name]

    @classmethod
    def register_provider(
        cls,
        name: str,
        provider: type[BaseProvider],
    ) -> None:
        """
        Register a new AI provider.
        """

        cls._provider_classes[
            name.lower()
        ] = provider

        logger.info(
            "Registered AI provider: %s",
            name,
        )

    @classmethod
    def clear_provider_cache(
        cls,
    ) -> None:
        """
        Clear cached AI providers.
        """

        cls._providers.clear()

    # ======================================================
    # OCR Providers
    # ======================================================

    _ocr_provider_classes: ClassVar[
        dict[str, type[BaseOCRProvider]]
    ] = {
        "paddle": PaddleOCRProvider,
    }

    _ocr_providers: ClassVar[
        dict[str, BaseOCRProvider]
    ] = {}

    @classmethod
    def get_ocr_provider(
        cls,
        provider: str | None = None,
    ) -> BaseOCRProvider:
        """
        Return a cached OCR provider instance.
        """

        provider_name = (
            provider or settings.ocr.OCR_PROVIDER
        ).strip().lower()

        if provider_name not in cls._ocr_provider_classes:

            logger.error(
                "Unsupported OCR provider requested: %s",
                provider_name,
            )

            raise ValueError(
                f"Unsupported OCR provider: {provider_name}"
            )

        if provider_name not in cls._ocr_providers:

            logger.info(
                "Initializing OCR provider: %s",
                provider_name,
            )

            provider_class = cls._ocr_provider_classes[
                provider_name
            ]

            cls._ocr_providers[
                provider_name
            ] = provider_class()

        return cls._ocr_providers[provider_name]

    @classmethod
    def register_ocr_provider(
        cls,
        name: str,
        provider: type[BaseOCRProvider],
    ) -> None:
        """
        Register a new OCR provider.
        """

        cls._ocr_provider_classes[
            name.lower()
        ] = provider

        logger.info(
            "Registered OCR provider: %s",
            name,
        )

    @classmethod
    def clear_ocr_provider_cache(
        cls,
    ) -> None:
        """
        Clear cached OCR providers.
        """

        cls._ocr_providers.clear()

    # ======================================================
    # Utilities
    # ======================================================

    @classmethod
    def clear_all_caches(
        cls,
    ) -> None:
        """
        Clear all cached provider instances.
        """

        cls._providers.clear()
        cls._ocr_providers.clear()

        logger.info(
            "All provider caches cleared.",
        )