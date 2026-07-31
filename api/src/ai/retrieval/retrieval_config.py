"""
Retrieval configuration.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalConfig:
    """
    Retrieval configuration.
    """

    VECTOR_LIMIT: int = 100

    BM25_LIMIT: int = 100

    DEFAULT_LIMIT: int = 20

    DEFAULT_TOP_K: int = 5

    RRF_K: int = 60

    MIN_HYBRID_RESULTS: int = 20


retrieval_config = RetrievalConfig()