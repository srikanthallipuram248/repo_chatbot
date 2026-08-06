from __future__ import annotations

import re
from typing import Any


class ContextBuilder:
    """
    Build LLM context from retrieved documents.

    Responsibilities
    ----------------
    - Clean retrieved text
    - Remove duplicate chunks
    - Enforce context size limits
    - Build source metadata
    """

    DEFAULT_MAX_CONTEXT_CHARS = 30_000
    MIN_CHUNK_LENGTH = 30
    MAX_CHUNK_SIZE = 4000

    def build(
        self,
        documents: list[dict[str, Any]],
        *,
        max_context_chars: int | None = None,
    ) -> dict[str, Any]:
        """
        Build LLM context and source metadata.
        """

        if not documents:
            return self._empty_result()

        documents = sorted(
            documents,
            key=lambda item: (
                item.get("reranker_score")
                or item.get("hybrid_score")
                or item.get("vector_score")
                or 0.0
            ),
            reverse=True,
        )

        max_chars = (
            max_context_chars
            or self.DEFAULT_MAX_CONTEXT_CHARS
        )

        context_parts: list[str] = []
        sources: list[dict[str, Any]] = []

        seen_chunks: set[str] = set()
        seen_documents: set[Any] = set()
        seen_texts: set[str] = set()

        current_size = 0

        for document in documents:

            cleaned_text = self._prepare_chunk(
                document=document,
                seen_chunks=seen_chunks,
                seen_texts=seen_texts,
            )

            if cleaned_text is None:
                continue

            if current_size + len(cleaned_text) > max_chars:
                break

            knowledge_type = document.get(
                "knowledge_type",
                "document",
            )

            filename = (
                document.get("filename")
                or "Unknown"
            )

            title = document.get("title")

            page = document.get("page_number")

            header_lines = [
                f"Knowledge Type: {knowledge_type.title()}",
                f"File: {filename}",
            ]

            if title:
                header_lines.append(f"Title: {title}")

            if page:
                header_lines.append(f"Page: {page}")

            header_lines.append("")

            context_parts.append(
                "\n".join(header_lines)
                + "\n"
                + cleaned_text
            )
            
            current_size += len(cleaned_text)

            source = self._build_source(
                document,
                seen_documents,
            )

            if source is not None:
                sources.append(source)

        return {
            "context": "\n\n".join(context_parts),
            "sources": sources,
            "statistics": {
                "chunks": len(context_parts),
                "sources": len(sources),
                "characters": current_size,
            },
        }

        This

    def _prepare_chunk(
        self,
        *,
        document: dict[str, Any],
        seen_chunks: set[str],
        seen_texts: set[str],
    ) -> str | None:
        """
        Validate, clean and deduplicate a chunk.
        """

        chunk_id = document.get("chunk_id")

        if chunk_id in seen_chunks:
            return None

        seen_chunks.add(chunk_id)

        knowledge_type = document.get(
            "knowledge_type",
            "document",
        )

        if knowledge_type == "image":

            sections = []

            if document.get("image_summary"):
                sections.append(
                    "Image Summary:\n"
                    + document["image_summary"]
                )

            if document.get("caption"):
                sections.append(
                    "Caption:\n"
                    + document["caption"]
                )

            if document.get("ocr_text"):
                sections.append(
                    "OCR Text:\n"
                    + document["ocr_text"]
                )

            if document.get("text"):
                sections.append(
                    "Additional Content:\n"
                    + document["text"]
                )

            text = "\n\n".join(sections)

        else:

            text = document.get("text") or ""

        text = self._clean_text(text)
        

        if len(text) > self.MAX_CHUNK_SIZE:
            text = text[:self.MAX_CHUNK_SIZE]

        if len(text) < self.MIN_CHUNK_LENGTH:
            return None

        normalized = text.lower()

        if normalized in seen_texts:
            return None

        seen_texts.add(normalized)

        return text

    def _build_source(
        self,
        document: dict[str, Any],
        seen_documents: set[Any],
    ) -> dict[str, Any] | None:
        """
        Build source metadata.
        """

        document_id = document.get("document_id")
        repository_id = document.get("repository_id")

        unique_key = (
            document_id
            if document_id is not None
            else (
                str(repository_id),
                document.get("filename"),
            )
        )

        if unique_key in seen_documents:
            return None

        seen_documents.add(unique_key)

        return {
            # -------------------------------------------------
            # IDs
            # -------------------------------------------------
            "document_id": document_id,

            "repository_id": (
                str(repository_id)
                if repository_id
                else None
            ),

            "drive_file_id": document.get(
                "drive_file_id"
            ),

            "chunk_id": (
                str(document.get("chunk_id"))
                if document.get("chunk_id")
                else None
            ),

            "chunk_index": document.get(
                "chunk_index"
            ),

            # -------------------------------------------------
            # File Information
            # -------------------------------------------------
            "filename": (
                document.get("filename")
                or document.get("title")
            ),

            "title": document.get("title"),

            "file_type": document.get(
                "file_type"
            ),

            "extension": document.get(
                "extension"
            ),

            "knowledge_type": document.get(
                "knowledge_type",
                "document",
            ),

            # -------------------------------------------------
            # Location
            # -------------------------------------------------
            "page_number": document.get(
                "page_number"
            ),

            # -------------------------------------------------
            # Scores
            # -------------------------------------------------
            "score": (
                document.get("reranker_score")
                or document.get("hybrid_score")
                or document.get("vector_score")
                or 0.0
            ),

            "reranker_score": document.get(
                "reranker_score"
            ),

            "hybrid_score": document.get(
                "hybrid_score"
            ),

            "vector_score": document.get(
                "vector_score"
            ),

            "bm25_score": document.get(
                "bm25_score"
            ),

            # -------------------------------------------------
            # Future Fields
            # -------------------------------------------------
            "image_summary": document.get(
                "image_summary"
            ),

            "caption": document.get(
                "caption"
            ),

            "ocr_text": document.get(
                "ocr_text"
            ),
        }
    
    @staticmethod
    def _clean_text(
        text: str,
    ) -> str:
        """
        Normalize whitespace.
        """

        text = text.strip()

        text = re.sub(
            r"\r\n?",
            "\n",
            text,
        )

        text = re.sub(
            r"[ \t]+",
            " ",
            text,
        )

        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text,
        )

        return text

    @staticmethod
    def _empty_result() -> dict[str, Any]:
        """
        Empty context response.
        """

        return {
            "context": "",
            "sources": [],
        }