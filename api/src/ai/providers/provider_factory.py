"""
AI, OCR and Vision Provider Factory.
"""

from __future__ import annotations

from typing import ClassVar

from src.ai.providers.base_ocr_provider import BaseOCRProvider
from src.ai.providers.base_provider import BaseProvider
from src.ai.providers.base_vision_provider import BaseVisionProvider
from src.ai.providers.groq_provider import GroqProvider
from src.ai.providers.groq_vision_provider import GroqVisionProvider
from src.ai.providers.paddle_ocr_provider import PaddleOCRProvider

from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class ProviderFactory:
    """
    Factory responsible for creating and caching providers.

    Supports:
        - AI / LLM providers
        - OCR providers
        - Vision / image-understanding providers

    Providers are cached by provider name so expensive clients/models
    are not recreated for every chat request.
    """

    # ======================================================
    # AI Providers
    # ======================================================

    _provider_classes: ClassVar[
        dict[str, type[BaseProvider]]
    ] = {
        "groq": GroqProvider,
    }

    _providers: ClassVar[
        dict[str, BaseProvider]
    ] = {}

    @classmethod
    def get_provider(
        cls,
        provider: str | None = None,
    ) -> BaseProvider:
        """
        Return a cached AI provider instance.
        """

        provider_name = (
            provider
            or settings.ai.DEFAULT_PROVIDER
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

        return cls._providers[
            provider_name
        ]

    @classmethod
    def register_provider(
        cls,
        name: str,
        provider: type[BaseProvider],
    ) -> None:
        """
        Register an AI provider.
        """

        provider_name = name.strip().lower()

        if not provider_name:
            raise ValueError(
                "Provider name cannot be empty."
            )

        cls._provider_classes[
            provider_name
        ] = provider

        logger.info(
            "Registered AI provider: %s",
            provider_name,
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
            provider
            or settings.ocr.OCR_PROVIDER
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

        return cls._ocr_providers[
            provider_name
        ]

    @classmethod
    def register_ocr_provider(
        cls,
        name: str,
        provider: type[BaseOCRProvider],
    ) -> None:
        """
        Register an OCR provider.
        """

        provider_name = name.strip().lower()

        if not provider_name:
            raise ValueError(
                "OCR provider name cannot be empty."
            )

        cls._ocr_provider_classes[
            provider_name
        ] = provider

        logger.info(
            "Registered OCR provider: %s",
            provider_name,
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
    # Vision Providers
    # ======================================================

    _vision_provider_classes: ClassVar[
        dict[str, type[BaseVisionProvider]]
    ] = {
        "groq": GroqVisionProvider,
    }

    _vision_providers: ClassVar[
        dict[str, BaseVisionProvider]
    ] = {}

    @classmethod
    def get_vision_provider(
        cls,
        provider: str | None = None,
    ) -> BaseVisionProvider:
        """
        Return a cached vision/image-understanding provider.

        The provider is selected from the configured AI provider
        unless an explicit provider name is supplied.
        """

        provider_name = (
            provider
            or settings.ai.DEFAULT_PROVIDER
        ).strip().lower()

        if provider_name not in cls._vision_provider_classes:
            logger.error(
                "Unsupported vision provider requested: %s",
                provider_name,
            )

            raise ValueError(
                f"Unsupported vision provider: {provider_name}"
            )

        if provider_name not in cls._vision_providers:
            logger.info(
                "Initializing vision provider: %s",
                provider_name,
            )

            provider_class = cls._vision_provider_classes[
                provider_name
            ]

            cls._vision_providers[
                provider_name
            ] = provider_class()

        return cls._vision_providers[
            provider_name
        ]

    @classmethod
    def register_vision_provider(
        cls,
        name: str,
        provider: type[BaseVisionProvider],
    ) -> None:
        """
        Register a vision provider.
        """

        provider_name = name.strip().lower()

        if not provider_name:
            raise ValueError(
                "Vision provider name cannot be empty."
            )

        cls._vision_provider_classes[
            provider_name
        ] = provider

        logger.info(
            "Registered vision provider: %s",
            provider_name,
        )

    @classmethod
    def clear_vision_provider_cache(
        cls,
    ) -> None:
        """
        Clear cached vision providers.
        """

        cls._vision_providers.clear()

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
        cls._vision_providers.clear()

        logger.info(
            "All provider caches cleared."
        )
