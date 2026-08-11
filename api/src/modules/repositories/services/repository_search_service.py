from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from src.ai.retrieval.hybrid_search_service import HybridSearchService

try:
    from src.ai.retrieval.reranker_service import RerankerService
except ImportError:
    RerankerService = None


class RepositorySearchService:
    """
    Repository-specific retrieval service.

    Responsibilities
    ----------------
    - Search only inside the requested repository.
    - Retrieve candidate repository chunks.
    - Apply repository/source filters.
    - Rerank retrieved code chunks.
    - Build LLM-ready context.
    - Normalize repository sources.
    - Return useful retrieval statistics.

    This service MUST NOT return repository dashboard data as
    the primary answer context.

    Example:

        User:
            Where is user registration implemented?

        Retrieval:
            register.php
            config.php
            users.sql

        Generation:
            LLM receives the actual code evidence.
    """

    DEFAULT_TOP_K = 10

    # Retrieve more candidates before reranking.
    # This is important for questions that require multiple
    # files to understand a complete flow.
    DEFAULT_CANDIDATE_MULTIPLIER = 4

    MIN_SCORE = 0.0

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.db = db

        self.hybrid_search = HybridSearchService(
            db=db,
        )

        self.reranker = (
            RerankerService()
            if RerankerService is not None
            else None
        )

    # ==========================================================
    # Public Search API
    # ==========================================================

    async def search(
        self,
        *,
        query: str,
        repository_id: UUID | str,
        top_k: int = DEFAULT_TOP_K,
    ) -> dict[str, Any]:
        """
        Search repository code and return LLM-ready evidence.

        Parameters
        ----------
        query:
            User's repository question.

        repository_id:
            Repository UUID used as a hard retrieval boundary.

        top_k:
            Maximum number of final evidence chunks.

        Returns
        -------
        dict
            {
                "query": ...,
                "repository_id": ...,
                "context": ...,
                "sources": [...],
                "results": [...],
                "statistics": {...},
                "metadata": {...},
            }
        """

        query = (query or "").strip()

        if not query:
            return self._empty_result(
                query=query,
                repository_id=repository_id,
            )

        repository_id_str = str(
            repository_id
        ).strip()

        if not repository_id_str:
            return self._empty_result(
                query=query,
                repository_id=repository_id,
            )

        top_k = max(
            1,
            min(
                int(top_k),
                50,
            ),
        )

        candidate_limit = max(
            top_k * self.DEFAULT_CANDIDATE_MULTIPLIER,
            20,
        )

        # ------------------------------------------------------
        # Hard repository boundary
        # ------------------------------------------------------
        #
        # Never allow another repository to leak into this
        # retrieval operation.
        #
        filters = {
            "repository_id": repository_id_str,
            "source_type": "repository",
        }

        # ------------------------------------------------------
        # Hybrid retrieval
        # ------------------------------------------------------

        search_results = self.hybrid_search.search(
            query=query,
            limit=candidate_limit,
            filters=filters,
        )

        # HybridSearchService implementations may be synchronous
        # or asynchronous. Support both without changing the public API.
        if hasattr(search_results, "__await__"):
            search_results = await search_results

        if search_results is None:
            search_results = []

        # Some implementations return a response object.
        search_results = self._normalize_collection(
            search_results
        )

        # ------------------------------------------------------
        # Safety filter
        # ------------------------------------------------------
        #
        # Even if the lower-level search service accidentally
        # returns something outside the requested repository,
        # remove it here before it reaches the LLM.
        #

        repository_results = [
            result
            for result in search_results
            if self._belongs_to_repository(
                result,
                repository_id_str,
            )
        ]

        # ------------------------------------------------------
        # Remove malformed results
        # ------------------------------------------------------

        repository_results = [
            result
            for result in repository_results
            if self._has_searchable_content(result)
        ]

        # ------------------------------------------------------
        # Reranking
        # ------------------------------------------------------

        if not repository_results:
            return self._empty_result(
                query=query,
                repository_id=repository_id_str,
                metadata={
                    "knowledge_type": "repository",
                    "repository_id": repository_id_str,
                    "repository_used": False,
                    "repository_evidence_available": False,
                    "retrieval_attempted": True,
                    "candidate_count": 0,
                    "result_count": 0,
                    "file_count": 0,
                    "reason": "No repository code evidence matched the query.",
                },
            )

        ranked_results = await self._rerank(
            query=query,
            results=repository_results,
            top_k=top_k,
        )

        # ------------------------------------------------------
        # Deduplicate chunks
        # ------------------------------------------------------

        ranked_results = self._deduplicate_results(
            ranked_results
        )

        # ------------------------------------------------------
        # File diversity
        # ------------------------------------------------------
        #
        # For repository questions, returning 10 chunks from
        # one file is often worse than returning evidence from
        # several relevant files.
        #
        # Keep strong results while encouraging file diversity.
        #

        ranked_results = self._ensure_file_diversity(
            ranked_results,
            top_k=top_k,
        )

        # ------------------------------------------------------
        # Build context
        # ------------------------------------------------------

        context = self._build_context(
            ranked_results
        )

        # ------------------------------------------------------
        # Build public sources
        # ------------------------------------------------------

        sources = self._build_sources(
            ranked_results
        )

        # ------------------------------------------------------
        # Statistics
        # ------------------------------------------------------

        statistics = self._build_statistics(
            candidate_results=repository_results,
            final_results=ranked_results,
        )

        return {
            "query": query,
            "repository_id": repository_id_str,
            "context": context,
            "sources": sources,
            "results": ranked_results,
            "statistics": statistics,
            "metadata": {
                "knowledge_type": "repository",
                "repository_id": repository_id_str,
                "repository_used": bool(ranked_results),
                "repository_evidence_available": bool(
                    context
                ),
                "result_count": len(
                    ranked_results
                ),
                "candidate_count": len(
                    repository_results
                ),
                "file_count": statistics[
                    "file_count"
                ],
            },
        }

    # ==========================================================
    # Reranking
    # ==========================================================

    async def _rerank(
        self,
        *,
        query: str,
        results: list[Any],
        top_k: int,
    ) -> list[Any]:
        """
        Rerank repository results.

        The existing reranker is preferred. If unavailable or
        unsuccessful, preserve the hybrid-search ordering.
        """

        if not results:
            return []

        if self.reranker is None:
            return results[:top_k]

        try:
            reranked = self.reranker.rerank(
                query=query,
                documents=results,
                top_k=top_k,
            )

            # Support both synchronous and asynchronous
            # reranker implementations.
            if hasattr(
                reranked,
                "__await__",
            ):
                reranked = await reranked

            if reranked:
                return self._normalize_collection(
                    reranked
                )[:top_k]

        except Exception:
            # Retrieval should remain functional even when
            # optional reranking fails.
            pass

        return results[:top_k]

    # ==========================================================
    # Result Normalization
    # ==========================================================

    @staticmethod
    def _normalize_collection(
        value: Any,
    ) -> list[Any]:
        """
        Convert common retrieval response shapes to a list.
        """

        if value is None:
            return []

        if isinstance(
            value,
            (list, tuple),
        ):
            return list(value)

        # Common response-object shapes.
        for attribute in (
            "results",
            "documents",
            "items",
            "matches",
        ):
            if hasattr(
                value,
                attribute,
            ):
                collection = getattr(
                    value,
                    attribute,
                )

                if collection is None:
                    return []

                if isinstance(
                    collection,
                    (list, tuple),
                ):
                    return list(collection)

        return [value]

    # ==========================================================
    # Repository Safety
    # ==========================================================

    @classmethod
    def _belongs_to_repository(
        cls,
        result: Any,
        repository_id: str,
    ) -> bool:
        """
        Ensure a retrieved chunk belongs to the requested
        repository.

        This is a second safety boundary after Qdrant filtering.
        """

        data = cls._to_dict(
            result
        )

        if not data:
            return False

        payload = data.get(
            "payload"
        )

        if isinstance(
            payload,
            dict,
        ):
            merged = {
                **payload,
                **data,
            }
        else:
            merged = data

        result_repository_id = (
            merged.get(
                "repository_id"
            )
            or merged.get(
                "repositoryId"
            )
        )

        if result_repository_id is None:
            return False

        return str(
            result_repository_id
        ) == repository_id

    # ==========================================================
    # Content Validation
    # ==========================================================

    @classmethod
    def _has_searchable_content(
        cls,
        result: Any,
    ) -> bool:
        """
        Ensure the result contains actual repository evidence.
        """

        data = cls._to_dict(
            result
        )

        payload = data.get(
            "payload"
        )

        if isinstance(
            payload,
            dict,
        ):
            data = {
                **payload,
                **data,
            }

        content = (
            data.get("text")
            or data.get("content")
            or data.get("chunk")
            or data.get("code")
        )

        return bool(
            str(content or "").strip()
        )

    # ==========================================================
    # Deduplication
    # ==========================================================

    @classmethod
    def _deduplicate_results(
        cls,
        results: list[Any],
    ) -> list[Any]:
        """
        Remove duplicate chunks while preserving ranking order.
        """

        unique: list[Any] = []
        seen: set[str] = set()

        for result in results:
            data = cls._to_dict(
                result
            )

            payload = data.get(
                "payload"
            )

            if isinstance(
                payload,
                dict,
            ):
                data = {
                    **payload,
                    **data,
                }

            identity = (
                data.get("chunk_id")
                or data.get("id")
                or data.get("file_path")
                or data.get("filename")
                or data.get("title")
            )

            if identity is None:
                identity = repr(
                    result
                )

            identity = str(
                identity
            )

            if identity in seen:
                continue

            seen.add(
                identity
            )

            unique.append(
                result
            )

        return unique

    # ==========================================================
    # File Diversity
    # ==========================================================

    @classmethod
    def _ensure_file_diversity(
        cls,
        results: list[Any],
        *,
        top_k: int,
    ) -> list[Any]:
        """
        Prefer evidence from multiple relevant files.

        Example:

            register.php
            config.php
            users.sql
            auth.php

        is generally more useful for a flow question than four
        chunks from register.php alone.
        """

        if len(results) <= top_k:
            return results

        selected: list[Any] = []
        remaining: list[Any] = []

        seen_files: set[str] = set()

        # First pass: one strong result per file.
        for result in results:
            file_path = cls._file_path(
                result
            )

            if (
                file_path
                and file_path not in seen_files
            ):
                selected.append(
                    result
                )

                seen_files.add(
                    file_path
                )

                if len(selected) >= top_k:
                    return selected

            else:
                remaining.append(
                    result
                )

        # Second pass: fill remaining slots with
        # strongest remaining chunks.
        for result in remaining:
            if len(selected) >= top_k:
                break

            selected.append(
                result
            )

        return selected[:top_k]

    # ==========================================================
    # Context
    # ==========================================================

    @classmethod
    def _build_context(
        cls,
        results: list[Any],
    ) -> str:
        """
        Build structured code context for the LLM.

        The format intentionally identifies every file so the
        model can explain cross-file flows accurately.
        """

        if not results:
            return ""

        blocks: list[str] = []

        for index, result in enumerate(
            results,
            start=1,
        ):
            data = cls._to_dict(
                result
            )

            payload = data.get(
                "payload"
            )

            if isinstance(
                payload,
                dict,
            ):
                data = {
                    **payload,
                    **data,
                }

            file_path = (
                data.get(
                    "file_path"
                )
                or data.get(
                    "filename"
                )
                or "unknown file"
            )

            language = (
                data.get(
                    "language"
                )
                or ""
            )

            chunk_type = (
                data.get(
                    "chunk_type"
                )
                or "code"
            )

            title = (
                data.get(
                    "title"
                )
                or ""
            )

            content = (
                data.get("text")
                or data.get("content")
                or data.get("chunk")
                or data.get("code")
                or ""
            )

            content = str(
                content
            ).strip()

            if not content:
                continue

            metadata_lines = []

            for key in (
                "module_name",
                "class_name",
                "function_name",
                "api_path",
                "http_method",
                "framework",
            ):
                value = data.get(
                    key
                )

                if value is not None:
                    metadata_lines.append(
                        f"{key}: {value}"
                    )

            metadata_text = ""

            if metadata_lines:
                metadata_text = (
                    "\nMetadata:\n"
                    + "\n".join(
                        metadata_lines
                    )
                )

            title_text = (
                f"\nTitle: {title}"
                if title
                else ""
            )

            language_hint = (
                f" language={language}"
                if language
                else ""
            )

            blocks.append(
                (
                    f"--- Repository Evidence "
                    f"{index} ---\n"
                    f"File: {file_path}\n"
                    f"Chunk Type: {chunk_type}"
                    f"{language_hint}"
                    f"{title_text}"
                    f"{metadata_text}\n\n"
                    f"Code / Content:\n"
                    f"{content}\n"
                    f"--- End Evidence {index} ---"
                )
            )

        return "\n\n".join(
            blocks
        )

    # ==========================================================
    # Sources
    # ==========================================================

    @classmethod
    def _build_sources(
        cls,
        results: list[Any],
    ) -> list[dict[str, Any]]:
        """
        Convert retrieval results into public source objects.
        """

        sources: list[dict[str, Any]] = []

        for result in results:
            data = cls._to_dict(
                result
            )

            payload = data.get(
                "payload"
            )

            if isinstance(
                payload,
                dict,
            ):
                data = {
                    **payload,
                    **data,
                }

            repository_id = (
                data.get(
                    "repository_id"
                )
            )

            chunk_id = (
                data.get(
                    "chunk_id"
                )
                or data.get(
                    "id"
                )
            )

            file_path = (
                data.get(
                    "file_path"
                )
                or data.get(
                    "filename"
                )
                or "Unknown file"
            )

            title = (
                data.get(
                    "title"
                )
                or file_path
            )

            score = cls._score(
                data
            )

            sources.append(
                {
                    "type": "repository",
                    "knowledge_type": "repository",
                    "repository_id": (
                        str(repository_id)
                        if repository_id is not None
                        else None
                    ),
                    "chunk_id": (
                        str(chunk_id)
                        if chunk_id is not None
                        else None
                    ),
                    "filename": str(
                        file_path
                    ),
                    "file_path": str(
                        file_path
                    ),
                    "title": str(
                        title
                    ),
                    "language": data.get(
                        "language"
                    ),
                    "chunk_type": data.get(
                        "chunk_type"
                    ),
                    "score": score,
                    "metadata": cls._source_metadata(
                        data
                    ),
                }
            )

        return sources

    # ==========================================================
    # Statistics
    # ==========================================================

    @classmethod
    def _build_statistics(
        cls,
        *,
        candidate_results: list[Any],
        final_results: list[Any],
    ) -> dict[str, Any]:
        """
        Return retrieval statistics useful for debugging and
        AI response metadata.
        """

        files = {
            cls._file_path(
                result
            )
            for result in final_results
            if cls._file_path(
                result
            )
        }

        languages = {
            cls._language(
                result
            )
            for result in final_results
            if cls._language(
                result
            )
        }

        scores = [
            cls._score(
                cls._to_dict(result)
            )
            for result in final_results
        ]

        scores = [
            score
            for score in scores
            if score > cls.MIN_SCORE
        ]

        return {
            "candidate_count": len(
                candidate_results
            ),
            "result_count": len(
                final_results
            ),
            "file_count": len(
                files
            ),
            "files": sorted(
                files
            ),
            "languages": sorted(
                languages
            ),
            "average_score": (
                sum(scores) / len(scores)
                if scores
                else 0.0
            ),
            "max_score": (
                max(scores)
                if scores
                else 0.0
            ),
        }

    # ==========================================================
    # Empty Result
    # ==========================================================

    @staticmethod
    def _empty_result(
        *,
        query: str,
        repository_id: UUID | str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        repository_id_str = str(
            repository_id
        )

        return {
            "query": query,
            "repository_id": repository_id_str,
            "context": "",
            "sources": [],
            "results": [],
            "statistics": {
                "candidate_count": 0,
                "result_count": 0,
                "file_count": 0,
                "files": [],
                "languages": [],
                "average_score": 0.0,
                "max_score": 0.0,
            },
            "metadata": {
                "knowledge_type": "repository",
                "repository_id": repository_id_str,
                "repository_used": False,
                "repository_evidence_available": False,
                "result_count": 0,
                "candidate_count": 0,
                "file_count": 0,
                **(metadata or {}),
            },
        }

    # ==========================================================
    # Generic Object Helpers
    # ==========================================================

    @staticmethod
    def _to_dict(
        value: Any,
    ) -> dict[str, Any]:
        """
        Convert Pydantic models, dictionaries and common search
        result objects into dictionaries.
        """

        if value is None:
            return {}

        if isinstance(
            value,
            dict,
        ):
            return dict(
                value
            )

        if hasattr(
            value,
            "model_dump",
        ):
            try:
                return value.model_dump()
            except Exception:
                pass

        if hasattr(
            value,
            "dict",
        ):
            try:
                return value.dict()
            except Exception:
                pass

        try:
            return {
                key: getattr(
                    value,
                    key,
                )
                for key in (
                    "id",
                    "chunk_id",
                    "repository_id",
                    "file_path",
                    "filename",
                    "title",
                    "text",
                    "content",
                    "code",
                    "chunk",
                    "chunk_type",
                    "language",
                    "score",
                    "payload",
                    "metadata",
                    "module_name",
                    "class_name",
                    "function_name",
                    "api_path",
                    "http_method",
                    "framework",
                )
                if hasattr(
                    value,
                    key,
                )
            }
        except Exception:
            return {}

    # ==========================================================
    # Field Helpers
    # ==========================================================

    @classmethod
    def _file_path(
        cls,
        result: Any,
    ) -> str:
        data = cls._to_dict(
            result
        )

        payload = data.get(
            "payload"
        )

        if isinstance(
            payload,
            dict,
        ):
            data = {
                **payload,
                **data,
            }

        return str(
            data.get(
                "file_path"
            )
            or data.get(
                "filename"
            )
            or ""
        ).strip()

    @classmethod
    def _language(
        cls,
        result: Any,
    ) -> str:
        data = cls._to_dict(
            result
        )

        payload = data.get(
            "payload"
        )

        if isinstance(
            payload,
            dict,
        ):
            data = {
                **payload,
                **data,
            }

        return str(
            data.get(
                "language"
            )
            or ""
        ).strip()

    @staticmethod
    def _score(
        data: dict[str, Any],
    ) -> float:
        value = (
            data.get(
                "score"
            )
            or data.get(
                "rerank_score"
            )
            or data.get(
                "similarity"
            )
            or 0.0
        )

        try:
            return float(
                value
            )
        except (
            TypeError,
            ValueError,
        ):
            return 0.0

    @staticmethod
    def _source_metadata(
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Preserve useful code metadata without putting the
        complete raw Qdrant object into the API response.
        """

        allowed = (
            "module_name",
            "class_name",
            "function_name",
            "api_path",
            "http_method",
            "framework",
            "parser",
            "chunk_type",
            "is_async",
            "is_method",
            "imports",
            "classes",
            "functions",
            "apis",
        )

        return {
            key: data.get(
                key
            )
            for key in allowed
            if data.get(
                key
            ) is not None
        }