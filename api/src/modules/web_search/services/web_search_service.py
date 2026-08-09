"""
Provider-independent Web Search Service.

Responsibilities
----------------
- Accept a generic WebSearchRequest.
- Also support legacy/generic question/query calls.
- Normalize the incoming search query.
- Delegate execution to the configured Web provider.
- Return the application's standard WebSearchResponse.
- Fail safely so the AI/retrieval layer can continue.

This service does NOT:
- classify user intent
- inspect question-specific keywords
- generate the final AI answer
- know about conversations
- contain application-specific question rules
- contain provider-specific search logic
"""

from __future__ import annotations

import logging
from typing import Any

from src.modules.web_search.providers.provider_factory import (
    WebSearchProviderFactory,
)
from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.schemas.web_search_response import (
    WebSearchResponse,
)

logger = logging.getLogger(__name__)


class WebSearchService:
    """
    Provider-independent Web Search capability.

    The service supports two calling styles:

    1. Preferred:
        await service.search(
            WebSearchRequest(...)
        )

    2. Generic keyword-based:
        await service.search(
            question="latest AI news"
        )

        await service.search(
            query="latest AI news"
        )

    Provider-specific implementation remains inside the
    configured provider.
    """

    # ==========================================================
    # INITIALIZATION
    # ==========================================================

    def __init__(self) -> None:
        self._provider = (
            WebSearchProviderFactory.create_provider()
        )

        logger.info(
            "WebSearchService initialized | provider=%s",
            self.provider_name,
        )

    # ==========================================================
    # PROVIDER
    # ==========================================================

    @property
    def provider_name(self) -> str:
        """
        Return the configured provider name safely.
        """

        return str(
            getattr(
                self._provider,
                "provider_name",
                type(self._provider).__name__,
            )
        )

    # ==========================================================
    # PUBLIC SEARCH
    # ==========================================================

    async def search(
        self,
        request: WebSearchRequest | None = None,
        *,
        question: str | None = None,
        query: str | None = None,
        filters: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> WebSearchResponse:
        """
        Execute a Web search.

        Preferred usage:

            await service.search(
                WebSearchRequest(
                    query="latest LLM news"
                )
            )

        Also supports:

            await service.search(
                question="latest LLM news"
            )

        or:

            await service.search(
                query="latest LLM news"
            )

        If a WebSearchRequest is supplied, it is used directly
        after safe normalization.

        This compatibility layer fixes callers that pass a
        WebSearchRequest positionally.
        """

        # ------------------------------------------------------
        # Case 1:
        # A WebSearchRequest was supplied directly.
        # ------------------------------------------------------

        if isinstance(
            request,
            WebSearchRequest,
        ):
            search_request = self._normalize_request(
                request
            )

        # ------------------------------------------------------
        # Case 2:
        # Generic question/query call.
        # ------------------------------------------------------

        else:
            search_query = self._normalize_query(
                query=query,
                question=question,
            )

            if not search_query:
                return self._failure(
                    query="",
                    error="Search query cannot be empty.",
                )

            # Merge generic kwargs into metadata.

            merged_metadata: dict[str, Any] = {}

            if isinstance(
                metadata,
                dict,
            ):
                merged_metadata.update(
                    metadata
                )

            if kwargs:
                merged_metadata.update(
                    {
                        key: value
                        for key, value in kwargs.items()
                        if value is not None
                    }
                )

            search_request = self._build_request(
                query=search_query,
                filters=filters,
                metadata=merged_metadata,
            )

        # ------------------------------------------------------
        # Validate normalized request.
        # ------------------------------------------------------

        search_query = self._normalize_query(
            query=getattr(
                search_request,
                "query",
                None,
            ),
            question=None,
        )

        if not search_query:
            return self._failure(
                query="",
                error="Search query cannot be empty.",
            )

        # ------------------------------------------------------
        # Execute provider.
        # ------------------------------------------------------

        try:
            logger.info(
                "Web search START | provider=%s | query=%r",
                self.provider_name,
                search_query,
            )

            response = await self._provider.search(
                search_request
            )

            logger.info(
                "Web search END | provider=%s | "
                "query=%r | success=%s | results=%s",
                self.provider_name,
                search_query,
                getattr(
                    response,
                    "success",
                    None,
                ),
                self._result_count(
                    response
                ),
            )

            return response

        except Exception as exc:
            logger.exception(
                "Web search FAILED | provider=%s | query=%r",
                self.provider_name,
                search_query,
            )

            return self._failure(
                query=search_query,
                error=str(exc),
            )

    # ==========================================================
    # REQUEST NORMALIZATION
    # ==========================================================

    @classmethod
    def _normalize_request(
        cls,
        request: WebSearchRequest,
    ) -> WebSearchRequest:
        """
        Normalize an existing WebSearchRequest.

        The request is reconstructed through the Pydantic model
        so the service maintains a stable application contract.
        """

        values = cls._model_dump(
            request
        )

        query = cls._normalize_query(
            query=values.get(
                "query"
            ),
            question=None,
        )

        values["query"] = query

        request_values = (
            cls._filter_request_fields(
                values
            )
        )

        return WebSearchRequest(
            **request_values
        )

    # ==========================================================
    # QUERY NORMALIZATION
    # ==========================================================

    @staticmethod
    def _normalize_query(
        *,
        query: str | None,
        question: str | None,
    ) -> str:
        """
        Normalize the incoming semantic search query.

        No keyword inspection or question-specific
        transformation happens here.
        """

        value = (
            query
            if query is not None
            else question
        )

        if not isinstance(
            value,
            str,
        ):
            return ""

        return value.strip()

    # ==========================================================
    # REQUEST BUILDING
    # ==========================================================

    @classmethod
    def _build_request(
        cls,
        *,
        query: str,
        filters: dict[str, Any] | None,
        metadata: dict[str, Any] | None,
    ) -> WebSearchRequest:
        """
        Convert generic router/service information into
        WebSearchRequest.
        """

        values: dict[str, Any] = {
            "query": query,
        }

        if isinstance(
            filters,
            dict,
        ):
            values.update(
                cls._supported_request_fields(
                    filters
                )
            )

        if isinstance(
            metadata,
            dict,
        ):
            values.update(
                cls._supported_request_fields(
                    metadata
                )
            )

        request_values = (
            cls._filter_request_fields(
                values
            )
        )

        return WebSearchRequest(
            **request_values
        )

    # ==========================================================
    # MODEL DUMP
    # ==========================================================

    @staticmethod
    def _model_dump(
        request: WebSearchRequest,
    ) -> dict[str, Any]:
        """
        Support both Pydantic v2 and Pydantic v1.
        """

        model_dump = getattr(
            request,
            "model_dump",
            None,
        )

        if callable(model_dump):
            return model_dump()

        dict_method = getattr(
            request,
            "dict",
            None,
        )

        if callable(dict_method):
            return dict_method()

        return {
            "query": getattr(
                request,
                "query",
                "",
            )
        }

    # ==========================================================
    # REQUEST FIELD FILTERING
    # ==========================================================

    @staticmethod
    def _filter_request_fields(
        values: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Only pass fields supported by WebSearchRequest.

        Supports:
        - Pydantic v2
        - Pydantic v1
        """

        fields = None

        # ------------------------------------------------------
        # Pydantic v2
        # ------------------------------------------------------

        try:
            fields = (
                WebSearchRequest.model_fields
            )
        except AttributeError:
            pass

        # ------------------------------------------------------
        # Pydantic v1
        # ------------------------------------------------------

        if fields is None:
            fields = getattr(
                WebSearchRequest,
                "__fields__",
                None,
            )

        # ------------------------------------------------------
        # Unknown schema implementation
        # ------------------------------------------------------

        if fields is None:
            return {
                "query": values.get(
                    "query",
                    "",
                )
            }

        return {
            key: value
            for key, value in values.items()
            if (
                key in fields
                and value is not None
            )
        }

    # ==========================================================
    # SUPPORTED GENERIC FIELDS
    # ==========================================================

    @staticmethod
    def _supported_request_fields(
        values: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Remove None values while preserving generic
        provider-independent request metadata.
        """

        if not isinstance(
            values,
            dict,
        ):
            return {}

        return {
            key: value
            for key, value in values.items()
            if value is not None
        }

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
        Return a normalized failed WebSearchResponse.

        Failures are represented as data so the router can
        continue executing other capabilities.
        """

        return WebSearchResponse(
            provider=self.provider_name,
            query=query,
            answer=None,
            results=[],
            success=False,
            error=error,
        )

    # ==========================================================
    # RESPONSE HELPERS
    # ==========================================================

    @staticmethod
    def _result_count(
        response: Any,
    ) -> int:
        """
        Safely determine the number of search results.
        """

        results = getattr(
            response,
            "results",
            None,
        )

        if isinstance(
            results,
            (list, tuple),
        ):
            return len(results)

        return 0