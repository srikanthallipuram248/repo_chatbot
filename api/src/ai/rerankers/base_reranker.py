"""
Enterprise Base Reranker
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseReranker(ABC):
    """
    Base interface for all rerankers.

    Implementations:
        - Cross Encoder
        - Cohere
        - Jina
        - OpenAI
    """

    @abstractmethod
    def rerank(
        self,
        *,
        query: str,
        documents: list[dict[str, Any]],
        top_k: int,
    ) -> list[dict[str, Any]]:
        """
        Re-rank retrieved documents.

        Returns:
            Ranked documents ordered by relevance.
        """
        raise NotImplementedError