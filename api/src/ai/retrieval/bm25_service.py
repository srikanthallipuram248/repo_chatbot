"""
Generic BM25 ranking service.

Ranks an already prepared collection of searchable records.
"""

from __future__ import annotations

import re
from typing import Any, Sequence

from rank_bm25 import BM25Okapi


class BM25Service:
    """Stateless BM25 ranker."""

    _TOKEN_PATTERN = re.compile(r"\w+")

    @classmethod
    def search(
        cls,
        *,
        query: str,
        documents: Sequence[dict[str, Any]],
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        if not query or not documents or limit <= 0:
            return []

        corpus = [
            cls._tokenize(
                " ".join(
                    str(document.get(field) or "")
                    for field in (
                        "filename",
                        "title",
                        "text",
                    )
                )
            )
            for document in documents
        ]

        query_tokens = cls._tokenize(query)

        if not query_tokens:
            return []

        scores = BM25Okapi(
            corpus
        ).get_scores(query_tokens)

        max_score = max(
            scores,
            default=0.0,
        )

        ranked = sorted(
            zip(documents, scores),
            key=lambda item: item[1],
            reverse=True,
        )

        return [
            {
                **document,
                "bm25_score": float(score),
                "bm25_normalized": (
                    float(score) / max_score
                    if max_score > 0
                    else 0.0
                ),
            }
            for document, score in ranked[:limit]
        ]

    @classmethod
    def _tokenize(
        cls,
        text: str,
    ) -> list[str]:
        return cls._TOKEN_PATTERN.findall(
            text.lower()
        )