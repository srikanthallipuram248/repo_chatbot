"""
Reciprocal Rank Fusion.

Combines independently retrieved candidates using rank-based fusion.
"""

from __future__ import annotations

from typing import Any


class ReciprocalRankFusion:
    """Generic rank fusion for dense and sparse retrieval."""

    def fuse(
        self,
        *,
        vector_results: list[dict[str, Any]],
        bm25_results: list[dict[str, Any]],
        k: int = 60,
    ) -> list[dict[str, Any]]:
        """
        Merge dense and sparse retrieval results.

        Documents appearing in both result sets receive
        a higher combined RRF score.
        """

        if k <= 0:
            raise ValueError(
                "k must be greater than zero."
            )

        results: dict[str, dict[str, Any]] = {}

        self._merge(
            results=results,
            documents=vector_results,
            k=k,
            source="vector",
        )

        self._merge(
            results=results,
            documents=bm25_results,
            k=k,
            source="bm25",
        )

        ranked = sorted(
            results.values(),
            key=lambda item: (
                item.get("rrf_score", 0.0),
                item.get("vector_score", 0.0),
                item.get("bm25_normalized", 0.0),
            ),
            reverse=True,
        )

        return ranked

    # =========================================================
    # Merge
    # =========================================================

    def _merge(
        self,
        *,
        results: dict[str, dict[str, Any]],
        documents: list[dict[str, Any]],
        k: int,
        source: str,
    ) -> None:
        """
        Add ranked documents to the fusion result.
        """

        for rank, document in enumerate(
            documents,
            start=1,
        ):
            self._add(
                results=results,
                document=document,
                rank=rank,
                k=k,
                source=source,
            )

    # =========================================================
    # Add
    # =========================================================

    @staticmethod
    def _add(
        *,
        results: dict[str, dict[str, Any]],
        document: dict[str, Any],
        rank: int,
        k: int,
        source: str,
    ) -> None:
        """
        Add one document to the RRF result.
        """

        key = ReciprocalRankFusion._document_key(
            document
        )

        if key is None:
            return

        item = results.setdefault(
            key,
            document.copy(),
        )

        item["rrf_score"] = (
            float(
                item.get(
                    "rrf_score",
                    0.0,
                )
            )
            + 1.0 / (k + rank)
        )

        item.setdefault(
            "rrf_sources",
            [],
        )

        if source not in item["rrf_sources"]:
            item["rrf_sources"].append(
                source
            )

    # =========================================================
    # Identity
    # =========================================================

    @staticmethod
    def _document_key(
        document: dict[str, Any],
    ) -> str | None:
        """
        Return a stable identity for a retrieval candidate.

        Chunk ID is preferred because both dense and BM25
        operate on the same document chunks.
        """

        if document.get("chunk_id") is not None:
            return f"chunk:{document['chunk_id']}"

        if document.get("vector_id") is not None:
            return f"vector:{document['vector_id']}"

        document_id = document.get(
            "document_id"
        )

        chunk_index = document.get(
            "chunk_index"
        )

        if (
            document_id is not None
            and chunk_index is not None
        ):
            return (
                f"document:{document_id}:"
                f"chunk:{chunk_index}"
            )

        source_id = document.get(
            "source_id"
        )

        source_type = document.get(
            "source_type"
        )

        if source_id is not None:
            return (
                f"source:"
                f"{source_type or 'unknown'}:"
                f"{source_id}"
            )

        return None