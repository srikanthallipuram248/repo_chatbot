"""
Reciprocal Rank Fusion.
"""

from typing import Any


class ReciprocalRankFusion:
    """
    Merge sparse and dense retrieval results.

    Reference:
    Cormack et al. (2009)
    """

    def fuse(
        self,
        *,
        vector_results: list[dict[str, Any]],
        bm25_results: list[dict[str, Any]],
        k: int = 60,
    ) -> list[dict[str, Any]]:

        scores: dict[int, dict] = {}

        for rank, doc in enumerate(
            vector_results,
            start=1,
        ):

            chunk_id = doc["chunk_id"]

            item = scores.setdefault(
                chunk_id,
                doc.copy(),
            )

            item["rrf_score"] = (
                item.get(
                    "rrf_score",
                    0.0,
                )
                + 1 / (k + rank)
            )

        for rank, doc in enumerate(
            bm25_results,
            start=1,
        ):

            chunk_id = doc["chunk_id"]

            item = scores.setdefault(
                chunk_id,
                doc.copy(),
            )

            item["rrf_score"] = (
                item.get(
                    "rrf_score",
                    0.0,
                )
                + 1 / (k + rank)
            )

        return sorted(
            scores.values(),
            key=lambda d: d["rrf_score"],
            reverse=True,
        )