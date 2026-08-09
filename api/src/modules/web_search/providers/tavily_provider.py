"""
Tavily Web Search Provider.

Implements BaseWebSearchProvider using the
official Tavily asynchronous Python SDK.

Responsibilities
----------------
- Execute Web search through Tavily.
- Normalize Tavily results.
- Preserve useful source metadata.
- Fail safely so other knowledge sources can continue.

This provider does NOT:
- classify user intent
- inspect question-specific keywords
- generate the final AI answer
- decide whether Web search should run
- contain application-specific question rules
"""

from __future__ import annotations

from typing import Any

from tavily import AsyncTavilyClient

from src.core.config import settings
from src.core.logging import get_logger

from src.modules.web_search.providers.base_provider import (
    BaseWebSearchProvider,
)
from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.schemas.web_search_response import (
    SearchResult,
    WebSearchResponse,
)


logger = get_logger(__name__)


class TavilyProvider(BaseWebSearchProvider):
    """
    Tavily implementation of the generic Web-search provider.
    """

    def __init__(self) -> None:
        api_key = (
            getattr(
                settings.ai,
                "TAVILY_API_KEY",
                None,
            )
            or ""
        ).strip()

        if not api_key:
            raise ValueError(
                "TAVILY_API_KEY is not configured."
            )

        self._client = AsyncTavilyClient(
            api_key=api_key,
        )

        logger.info(
            "Tavily Web provider initialized."
        )

    # ==========================================================
    # PROVIDER NAME
    # ==========================================================

    @property
    def provider_name(self) -> str:
        return "tavily"

    # ==========================================================
    # SEARCH
    # ==========================================================

    async def search(
        self,
        request: WebSearchRequest,
    ) -> WebSearchResponse:
        """
        Execute a Tavily search.

        The request controls:
            - query
            - search depth
            - result count
            - provider answer
            - raw content
            - images
        """

        query = (
            request.query or ""
        ).strip()

        if not query:
            return self._failure(
                query="",
                error="Search query cannot be empty.",
            )

        try:
            logger.info(
                "Tavily search START | "
                "query=%r | "
                "depth=%s | "
                "max_results=%s",
                query,
                request.search_depth,
                request.max_results,
            )

            response = await self._client.search(
                query=query,
                search_depth=request.search_depth,
                max_results=request.max_results,
                include_answer=request.include_answer,
                include_raw_content=(
                    request.include_raw_content
                ),
                include_images=(
                    request.include_images
                ),
            )

            if not isinstance(
                response,
                dict,
            ):
                return self._failure(
                    query=query,
                    error=(
                        "Tavily returned "
                        "an invalid response."
                    ),
                )

            results = self._normalize_results(
                response.get(
                    "results",
                    [],
                )
            )

            answer = self._normalize_answer(
                response.get("answer")
            )

            logger.info(
                "Tavily search END | "
                "query=%r | "
                "results=%d | "
                "answer=%s",
                query,
                len(results),
                bool(answer),
            )

            return WebSearchResponse(
                provider=self.provider_name,
                query=query,
                answer=answer,
                results=results,
                success=True,
            )

        except Exception as exc:

            logger.exception(
                "Tavily search FAILED | "
                "query=%r",
                query,
            )

            return self._failure(
                query=query,
                error=str(exc),
            )

    # ==========================================================
    # RESULT NORMALIZATION
    # ==========================================================

    @staticmethod
    def _normalize_results(
        raw_results: Any,
    ) -> list[SearchResult]:
        """
        Normalize Tavily search results.

        Invalid individual results are skipped.

        Provider-specific fields that are not part of the
        common SearchResult contract are preserved in metadata.
        """

        if not isinstance(
            raw_results,
            list,
        ):
            return []

        results: list[SearchResult] = []

        known_fields = {
            "title",
            "url",
            "content",
            "score",
            "raw_content",
            "published_date",
        }

        for item in raw_results:

            if not isinstance(
                item,
                dict,
            ):
                continue

            title = (
                item.get("title")
                or ""
            )

            url = (
                item.get("url")
                or ""
            )

            content = (
                item.get("content")
                or ""
            )

            # --------------------------------------------------
            # Normalize score
            # --------------------------------------------------

            score = (
                TavilyProvider._normalize_score(
                    item.get("score")
                )
            )

            # --------------------------------------------------
            # Optional source information
            # --------------------------------------------------

            raw_content = (
                item.get("raw_content")
            )

            if raw_content is not None:
                raw_content = str(
                    raw_content
                )

            published_date = (
                item.get("published_date")
            )

            if published_date is not None:
                published_date = str(
                    published_date
                )

            # --------------------------------------------------
            # Preserve additional provider metadata
            # --------------------------------------------------

            metadata = {
                key: value
                for key, value in item.items()
                if key not in known_fields
            }

            # --------------------------------------------------
            # Skip unusable result
            # --------------------------------------------------

            if not title and not url and not content:
                continue

            try:

                result = SearchResult(
                    title=str(title),
                    url=str(url),
                    content=str(content),
                    score=score,
                    raw_content=raw_content,
                    published_date=published_date,
                    metadata=metadata,
                )

                results.append(result)

            except Exception as exc:

                logger.warning(
                    "Skipping invalid Tavily result | "
                    "error=%s",
                    exc,
                )

        return results

    # ==========================================================
    # SCORE
    # ==========================================================

    @staticmethod
    def _normalize_score(
        value: Any,
    ) -> float | None:
        """
        Normalize provider relevance score.
        """

        if value is None:
            return None

        try:
            score = float(value)

        except (
            TypeError,
            ValueError,
        ):
            return None

        if score != score:
            return None

        return score

    # ==========================================================
    # ANSWER
    # ==========================================================

    @staticmethod
    def _normalize_answer(
        value: Any,
    ) -> str | None:
        """
        Normalize Tavily's optional generated answer.

        The application's AI engine remains responsible for
        generating the final user-facing response.
        """

        if value is None:
            return None

        if not isinstance(
            value,
            str,
        ):
            return str(value)

        value = value.strip()

        return value or None

    # ==========================================================
    # FAILURE
    # ==========================================================

    def _failure(
        self,
        *,
        query: str,
        error: str,
    ) -> WebSearchResponse:
        """
        Return a normalized failed response.
        """

        return WebSearchResponse(
            provider=self.provider_name,
            query=query,
            answer=None,
            results=[],
            success=False,
            error=error,
        )