from __future__ import annotations

from typing import Any


class ContextBuilder:
    """
    Build bounded, source-independent context for the LLM.

    Input:
        Ranked evidence items.

    Output:
        - bounded context
        - normalized source metadata
        - retrieval statistics

    The builder does not know which connector produced the evidence.

    Evidence may originate from any current or future capability.
    """

    DEFAULT_MAX_CONTEXT_CHARS = 30_000

    # =========================================================
    # Public API
    # =========================================================

    def build(
        self,
        documents: list[dict[str, Any]],
        *,
        max_context_chars: int | None = None,
    ) -> dict[str, Any]:
        """
        Build bounded LLM context from ranked evidence.

        `documents` is retained as the parameter name for backward
        compatibility with existing callers.

        Internally these objects are treated as generic evidence.
        """

        if not documents:
            return self._empty()

        max_chars = max(
            1,
            max_context_chars
            or self.DEFAULT_MAX_CONTEXT_CHARS,
        )

        ranked = sorted(
            documents,
            key=self._score,
            reverse=True,
        )

        parts: list[str] = []
        sources: list[dict[str, Any]] = []

        seen_items: set[str] = set()
        current_size = 0

        for evidence in ranked:

            if self._is_duplicate(
                evidence,
                seen_items,
            ):
                continue

            text = self._text(
                evidence
            )

            if not text:
                continue

            block = self._format_block(
                evidence,
                text,
            )

            block_size = len(block)

            if current_size + block_size > max_chars:
                continue

            parts.append(block)

            current_size += block_size

            sources.append(
                self._source(
                    evidence
                )
            )

        return {
            "context": "\n\n".join(parts),
            "sources": sources,
            "statistics": {
                "items": len(parts),
                "sources": len(sources),
                "characters": current_size,
                "max_context_chars": max_chars,
            },
        }

    # =========================================================
    # Duplicate Detection
    # =========================================================

    @staticmethod
    def _is_duplicate(
        evidence: dict[str, Any],
        seen_items: set[str],
    ) -> bool:
        """
        Remove duplicate evidence while preserving ranking.

        Prefer a stable evidence identifier when available.

        If no identifier exists, the item is not automatically
        considered a duplicate.
        """

        identifier = (
            evidence.get("evidence_id")
            or evidence.get("chunk_id")
            or evidence.get("id")
        )

        if identifier is None:
            return False

        key = str(identifier)

        if key in seen_items:
            return True

        seen_items.add(key)

        return False

    # =========================================================
    # Text
    # =========================================================

    @staticmethod
    def _text(
        evidence: dict[str, Any],
    ) -> str:
        """
        Resolve the actual evidence text.

        Supports the existing `text` and `content` fields.
        """

        value = (
            evidence.get("text")
            or evidence.get("content")
            or evidence.get("value")
            or ""
        )

        if not isinstance(
            value,
            str,
        ):
            return ""

        return value.strip()

    # =========================================================
    # Score
    # =========================================================

    @staticmethod
    def _score(
        evidence: dict[str, Any],
    ) -> float:
        """
        Resolve the best available ranking score.

        Supports existing retrieval scores while remaining
        independent of the retrieval implementation.
        """

        scores = (
            "score",
            "reranker_score",
            "hybrid_score",
            "vector_score",
            "bm25_normalized",
            "rrf_score",
        )

        for field in scores:

            value = evidence.get(
                field
            )

            if value is None:
                continue

            try:
                return float(
                    value
                )

            except (
                TypeError,
                ValueError,
            ):
                continue

        return 0.0

    # =========================================================
    # Context Formatting
    # =========================================================

    @classmethod
    def _format_block(
        cls,
        evidence: dict[str, Any],
        text: str,
    ) -> str:
        """
        Format one generic evidence item.

        No source-specific schema is required.

        Known descriptive fields are included when available.
        Additional metadata is preserved without requiring the
        builder to understand its meaning.
        """

        metadata = cls._metadata(
            evidence
        )

        source = cls._source_identity(
            evidence,
            metadata,
        )

        lines: list[str] = []

        source_type = source.get(
            "type"
        )

        source_name = source.get(
            "name"
        )

        source_id = source.get(
            "id"
        )

        if source_type:
            lines.append(
                f"Source Type: {source_type}"
            )

        if source_name:
            lines.append(
                f"Source: {source_name}"
            )

        if source_id:
            lines.append(
                f"Source ID: {source_id}"
            )

        # -----------------------------------------------------
        # Generic descriptive metadata
        # -----------------------------------------------------

        display_metadata = cls._display_metadata(
            evidence,
            metadata,
        )

        for key, value in display_metadata.items():

            lines.append(
                f"{cls._display_name(key)}: {value}"
            )

        lines.append("")
        lines.append(text)

        return "\n".join(
            lines
        )

    # =========================================================
    # Source Identity
    # =========================================================

    @classmethod
    def _source_identity(
        cls,
        evidence: dict[str, Any],
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Resolve generic source identity.

        Preferred structure:

            source:
                {
                    type: "...",
                    id: "...",
                    name: "..."
                }

        Legacy fields are supported as fallbacks.
        """

        source = evidence.get(
            "source"
        )

        if not isinstance(
            source,
            dict,
        ):
            source = metadata.get(
                "source"
            )

        if not isinstance(
            source,
            dict,
        ):
            source = {}

        source_type = (
            source.get("type")
            or evidence.get("knowledge_type")
            or metadata.get("source_type")
            or evidence.get("type")
            or metadata.get("knowledge_type")
        )

        source_id = (
            source.get("id")
            or evidence.get("source_id")
            or metadata.get("source_id")
        )

        source_name = (
            source.get("name")
            or evidence.get("name")
            or evidence.get("title")
            or evidence.get("filename")
            or metadata.get("name")
            or metadata.get("title")
            or metadata.get("filename")
        )

        return {
            "type": source_type,
            "id": source_id,
            "name": source_name,
        }

    # =========================================================
    # Metadata
    # =========================================================

    @staticmethod
    def _metadata(
        evidence: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Resolve metadata without assuming its schema.
        """

        metadata = evidence.get(
            "metadata"
        )

        if not isinstance(
            metadata,
            dict,
        ):
            return {}

        return dict(
            metadata
        )

    @classmethod
    def _display_metadata(
        cls,
        evidence: dict[str, Any],
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Select useful descriptive metadata.

        The builder does not require these fields; they are
        displayed only when supplied by the producing service.
        """

        ignored = {
            "source",
            "source_type",
            "source_id",
            "knowledge_type",

            # Internal retrieval information should not be
            # injected into the model context.
            "vector_score",
            "bm25_score",
            "bm25_normalized",
            "hybrid_score",
            "rrf_score",
            "reranker_score",

            # Internal identifiers.
            "chunk_id",
            "evidence_id",
        }

        result: dict[str, Any] = {}

        # Evidence-level metadata.
        for key, value in evidence.items():

            if key in {
                "text",
                "content",
                "value",
                "source",
                "metadata",
                "score",
                "vector_score",
                "bm25_score",
                "bm25_normalized",
                "hybrid_score",
                "rrf_score",
                "reranker_score",
                "chunk_id",
                "evidence_id",
                "id",
            }:
                continue

            if value is None:
                continue

            if isinstance(
                value,
                (str, int, float, bool),
            ):
                result[key] = value

        # Additional producer metadata.
        for key, value in metadata.items():

            if key in ignored:
                continue

            if key in result:
                continue

            if value is None:
                continue

            if isinstance(
                value,
                (str, int, float, bool),
            ):
                result[key] = value

        return result

    # =========================================================
    # Display Name
    # =========================================================

    @staticmethod
    def _display_name(
        key: str,
    ) -> str:
        """
        Convert metadata keys into readable labels.
        """

        return (
            str(key)
            .replace(
                "_",
                " ",
            )
            .strip()
            .title()
        )

    # =========================================================
    # Source Metadata
    # =========================================================

    @classmethod
    def _source(
        cls,
        evidence: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Return generic source information for the frontend.

        Existing metadata is preserved so current UI components
        can continue receiving useful information.
        """

        metadata = cls._metadata(
            evidence
        )

        source = cls._source_identity(
            evidence,
            metadata,
        )

        return {
            "source": source,

            "id": (
                evidence.get(
                    "source_id"
                )
                or source.get("id")
            ),

            "name": (
                source.get("name")
            ),

            "type": (
                source.get("type")
            ),

            "score": cls._score(
                evidence
            ),

            "metadata": metadata,
        }

    # =========================================================
    # Empty
    # =========================================================

    @staticmethod
    def _empty() -> dict[str, Any]:
        return {
            "context": "",
            "sources": [],
            "statistics": {
                "items": 0,
                "sources": 0,
                "characters": 0,
                "max_context_chars": 0,
            },
        }