from __future__ import annotations

import inspect
from typing import Any


class WorkspaceService:
    """
    Executes structured workspace/resource operations.

    Natural language, intent detection, retrieval, and answer generation
    are handled by other layers.

    This service only:
        IntentResult
            ↓
        resource operation
            ↓
        repository/service
            ↓
        structured result
    """

    def __init__(
        self,
        *,
        document_repository: Any = None,
        repository_repository: Any = None,
        conversation_repository: Any = None,
        google_drive_repository: Any = None,
    ) -> None:

        self.services = {
            "file": document_repository,
            "media": document_repository,
            "repository": repository_repository,
            "application": google_drive_repository,
            "conversation": conversation_repository,
        }

    # ==========================================================
    # Public
    # ==========================================================

    async def execute(
        self,
        *,
        user_id: int | None = None,
        intent: Any = None,
        **kwargs: Any,
    ) -> dict[str, Any]:

        operation = self._value(
            self._get(intent, "operation")
        )

        sources = self._values(
            self._get(intent, "sources")
        )

        entities = self._values(
            self._get(intent, "entities")
        )

        filters = self._dict(
            self._get(intent, "filters")
        )

        metadata = self._dict(
            self._get(intent, "metadata")
        )

        if not operation:
            return self._result()

        data: list[Any] = []

        for source in sources:

            service = self.services.get(source)

            if service is None:
                continue

            value = await self._execute_source(
                service=service,
                source=source,
                operation=operation,
                user_id=user_id,
                entities=entities,
                filters=filters,
                metadata=metadata,
                **kwargs,
            )

            if value is not None:
                data.append(value)

        return {
            "type": "workspace",
            "operation": operation,
            "sources": sources,
            "data": data,
            "metadata": metadata,
        }

    # ==========================================================
    # Source execution
    # ==========================================================

    async def _execute_source(
        self,
        *,
        service: Any,
        source: str,
        operation: str,
        user_id: int | None,
        entities: list[str],
        filters: dict[str, Any],
        metadata: dict[str, Any],
        **kwargs: Any,
    ) -> Any:

        methods = self._methods(
            source=source,
            operation=operation,
            filters=filters,
        )

        payload = {
            "user_id": user_id,
            "operation": operation,
            "entities": entities,
            "filters": filters,
            "metadata": metadata,
            **kwargs,
        }

        for name in methods:

            method = getattr(
                service,
                name,
                None,
            )

            if not callable(method):
                continue

            arguments = self._supported_kwargs(
                method,
                payload,
            )

            result = method(**arguments)

            if inspect.isawaitable(result):
                result = await result

            return self._normalize_result(
                result=result,
                operation=operation,
                source=source,
            )

        return None

    # ==========================================================
    # Repository operation selection
    # ==========================================================

    @staticmethod
    def _methods(
        *,
        source: str,
        operation: str,
        filters: dict[str, Any],
    ) -> tuple[str, ...]:

        methods: list[str] = []

        # ------------------------------------------------------
        # Explicit operation
        # ------------------------------------------------------

        operation_methods = {
            "count": ("count",),
            "list": (
                "get_all",
                "list",
                "get_recent",
            ),
            "get": (
                "get_by_id",
                "get_all",
            ),
            "search": (
                "search_by_name",
                "search",
            ),
            "read": (
                "get_by_id",
                "get_all",
            ),
            "summarize": (
                "get_by_id",
                "get_all",
            ),
        }

        methods.extend(
            operation_methods.get(
                operation,
                (
                    operation,
                    "execute",
                    "query",
                    "search",
                    "retrieve",
                ),
            )
        )

        # ------------------------------------------------------
        # Resource filters
        # ------------------------------------------------------

        mime_type = filters.get("mime_type")

        if mime_type:
            methods.insert(
                0,
                "get_by_mime_type",
            )

        mime_prefix = filters.get("mime_prefix")

        if mime_prefix:
            methods.insert(
                0,
                "get_by_mime_prefix",
            )

        resource_type = filters.get("resource_type")

        if resource_type == "image":
            methods.insert(
                0,
                "get_images",
            )

        # ------------------------------------------------------
        # Source-specific fallbacks
        # ------------------------------------------------------

        if source == "file":

            methods.extend(
                (
                    "get_recent",
                    "get_all",
                    "search_by_name",
                )
            )

        if source == "media":

            methods.insert(
                0,
                "get_images",
            )

        return tuple(
            dict.fromkeys(methods)
        )

    # ==========================================================
    # Result normalization
    # ==========================================================

    @staticmethod
    def _normalize_result(
        *,
        result: Any,
        operation: str,
        source: str,
    ) -> Any:

        if result is None:
            return None

        if operation == "count":
            return {
                "source": source,
                "count": int(result),
            }

        if isinstance(result, (list, tuple)):
            return {
                "source": source,
                "items": list(result),
                "count": len(result),
            }

        return result

    # ==========================================================
    # Safe argument handling
    # ==========================================================

    @staticmethod
    def _supported_kwargs(
        method: Any,
        values: dict[str, Any],
    ) -> dict[str, Any]:

        try:
            parameters = inspect.signature(
                method
            ).parameters

        except (TypeError, ValueError):
            return values

        if any(
            parameter.kind
            == inspect.Parameter.VAR_KEYWORD
            for parameter in parameters.values()
        ):
            return values

        return {
            key: value
            for key, value in values.items()
            if key in parameters
        }

    # ==========================================================
    # Intent helpers
    # ==========================================================

    @staticmethod
    def _get(
        value: Any,
        name: str,
    ) -> Any:

        if value is None:
            return None

        if isinstance(value, dict):
            return value.get(name)

        return getattr(
            value,
            name,
            None,
        )

    @staticmethod
    def _value(
        value: Any,
    ) -> str:

        if value is None:
            return ""

        return str(
            getattr(
                value,
                "value",
                value,
            )
        ).strip().lower()

    @classmethod
    def _values(
        cls,
        value: Any,
    ) -> list[str]:

        if not isinstance(
            value,
            (list, tuple, set),
        ):
            return []

        return list(
            dict.fromkeys(
                cls._value(item)
                for item in value
                if cls._value(item)
            )
        )

    @staticmethod
    def _dict(
        value: Any,
    ) -> dict[str, Any]:

        return (
            value
            if isinstance(value, dict)
            else {}
        )

    # ==========================================================
    # Empty result
    # ==========================================================

    @staticmethod
    def _result() -> dict[str, Any]:

        return {
            "type": "workspace",
            "operation": None,
            "sources": [],
            "data": [],
            "metadata": {},
        }
    
    
    def supports(
        self,
        *,
        source,
        operation,
    ) -> bool:
        return (
            source.value in self.services
            and operation.value
            in {
                "count",
                "list",
                "get",
                "search",
            }
        )