from __future__ import annotations

import logging
from threading import Lock

from src.ai.rerankers.base_reranker import BaseReranker
from src.ai.rerankers.cross_encoder_reranker import (
    CrossEncoderReranker,
)
from src.core.config import settings


logger = logging.getLogger(__name__)


class RerankerFactory:
    """
    Central factory for application rerankers.

    The rest of the application depends only on
    BaseReranker, so the implementation can be changed
    without changing retrieval code.
    """

    _instance: BaseReranker | None = None
    _lock = Lock()

    @classmethod
    def get_reranker(cls) -> BaseReranker:
        """
        Return the shared reranker instance.
        """

        if cls._instance is not None:
            return cls._instance

        with cls._lock:

            if cls._instance is not None:
                return cls._instance

            name = getattr(
                settings.ai,
                "RERANKER",
                "cross_encoder",
            ).lower()

            logger.info(
                "Initializing reranker: %s",
                name,
            )

            if name == "cross_encoder":

                cls._instance = (
                    CrossEncoderReranker()
                )

            else:

                raise ValueError(
                    f"Unsupported reranker: {name}"
                )

            logger.info(
                "Reranker ready: %s",
                name,
            )

        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """
        Reset the singleton.

        Useful for tests and configuration reloads.
        """

        with cls._lock:
            cls._instance = None