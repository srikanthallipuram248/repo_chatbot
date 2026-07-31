"""
Enterprise BM25 Search Service

Features
--------
- BM25 keyword ranking
- Improved tokenization
- Metadata preservation
- Normalized BM25 score
- Production-ready implementation
"""

from __future__ import annotations

import re
from typing import Any

from rank_bm25 import BM25Okapi


class BM25Service:
    """
    Enterprise BM25 keyword retrieval.

    Input
    -----
    query:
        User search query.

    documents:
        Candidate documents returned from vector search.

    Output
    ------
    Ranked documents with:

    - vector score
    - raw BM25 score
    - normalized BM25 score
    """

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """
        Simple tokenizer.

        Removes punctuation and converts to lowercase.

        Example:
            "Python, Login!" ->
            ["python", "login"]
        """

        if not text:
            return []

        return re.findall(r"\w+", text.lower())

    @classmethod
    def search(
        cls,
        *,
        query: str,
        documents: list[dict[str, Any]],
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """
        Rank vector search results using BM25.
        """

        if not documents:
            return []

        # ------------------------------------------
        # Build corpus
        # ------------------------------------------

        corpus = []

        for doc in documents:

            filename = doc.get("filename") or ""
            title = doc.get("title") or ""
            text = doc.get("text") or ""

            searchable_text = (
                f"{filename}\n"
                f"{title}\n"
                f"{text}"
            )

            corpus.append(
                cls._tokenize(searchable_text)
            )

        bm25 = BM25Okapi(corpus)

        query_tokens = cls._tokenize(query)

        scores = bm25.get_scores(query_tokens)

        max_score = max(scores) if len(scores) else 0.0

        ranked = sorted(
            zip(documents, scores),
            key=lambda item: item[1],
            reverse=True,
        )

        results: list[dict[str, Any]] = []

        for document, bm25_score in ranked[:limit]:

            result = document.copy()

            result["bm25_score"] = float(bm25_score)

            result["bm25_normalized"] = (
                float(bm25_score) / max_score
                if max_score > 0
                else 0.0
            )

            results.append(result)

        return results