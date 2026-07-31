"""
Enterprise Reranker Factory
"""

from __future__ import annotations

import logging

from src.ai.rerankers.base_reranker import BaseReranker
from src.ai.rerankers.cross_encoder_reranker import (
    CrossEncoderReranker,
)

logger = logging.getLogger(__name__)


class RerankerFactory:
    """
    Enterprise Reranker Factory.

    Responsibilities
    ----------------
    - Singleton instance
    - Future model switching
    - Centralized initialization
    """

    _instance: BaseReranker | None = None

    @classmethod
    def get_reranker(cls) -> BaseReranker:

        if cls._instance is None:

            logger.info(
                "Initializing Cross Encoder Reranker..."
            )

            cls._instance = CrossEncoderReranker()

            logger.info(
                "Cross Encoder Reranker Ready"
            )

        return cls._instance