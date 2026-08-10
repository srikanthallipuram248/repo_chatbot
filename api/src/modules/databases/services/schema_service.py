from __future__ import annotations

from copy import deepcopy
from typing import Any

from src.modules.databases.connectors.base_connector import BaseConnector


class SchemaService:
    """
    Generic database schema service.

    Reads schema information from the active connector and converts it into
    provider-neutral context for downstream services. No table, column,
    relationship, vendor, or business-domain information is hardcoded.
    """

    def __init__(self) -> None:
        self._schema_cache: dict[int, dict[str, Any]] = {}

    def load_schema(
        self,
        connector: BaseConnector,
        *,
        refresh: bool = False,
    ) -> dict[str, Any]:
        """Load the complete schema exposed by the connector."""
        self._validate_connector(connector)

        cache_key = id(connector)

        if not refresh and cache_key in self._schema_cache:
            return deepcopy(self._schema_cache[cache_key])

        schema: dict[str, Any] = {}

        for table_name in self._safe_tables(connector):
            try:
                columns = connector.get_table_schema(table_name)
            except Exception:
                # Keep accessible tables even when one table cannot be read.
                continue

            schema[table_name] = self._normalize_columns(columns)

        self._schema_cache[cache_key] = deepcopy(schema)
        return schema

    def get_tables(
        self,
        connector: BaseConnector,
    ) -> list[str]:
        self._validate_connector(connector)
        return self._safe_tables(connector)

    def get_table_schema(
        self,
        connector: BaseConnector,
        table_name: str,
    ) -> list[dict[str, Any]]:
        self._validate_connector(connector)

        name = self._normalize_table_name(table_name)

        return self._normalize_columns(
            connector.get_table_schema(name)
        )

    def clear_cache(
        self,
        connector: BaseConnector | None = None,
    ) -> None:
        """Clear all cached schemas or only one connector's schema."""
        if connector is None:
            self._schema_cache.clear()
            return

        self._schema_cache.pop(id(connector), None)

    def build_schema_context(
        self,
        connector: BaseConnector,
        *,
        refresh: bool = False,
    ) -> str:
        """
        Convert live schema metadata into compact LLM context.

        Only metadata actually supplied by the connector is rendered.
        """
        schema = self.load_schema(
            connector,
            refresh=refresh,
        )

        if not schema:
            return ""

        lines: list[str] = [
            "Database Schema",
            "",
        ]

        for table_name, columns in schema.items():
            lines.append(f"Table: {table_name}")

            if not columns:
                lines.append("  Columns: unavailable")
                lines.append("")
                continue

            for column in columns:
                name = column.get("name")

                if not name:
                    continue

                parts = [f"  - {name}"]

                column_type = column.get("type")
                if column_type is not None:
                    parts.append(f"({column_type})")

                nullable = column.get("nullable")
                if nullable is True:
                    parts.append("NULL")
                elif nullable is False:
                    parts.append("NOT NULL")

                for key, label in (
                    ("primary_key", "PRIMARY KEY"),
                    ("unique", "UNIQUE"),
                    ("default", "DEFAULT"),
                ):
                    value = column.get(key)

                    if value is None or value is False:
                        continue

                    parts.append(
                        label if value is True else f"{label} {value}"
                    )

                lines.append(" ".join(parts))

            lines.append("")

        return "\n".join(lines).strip()

    def refresh_schema(
        self,
        connector: BaseConnector,
    ) -> dict[str, Any]:
        return self.load_schema(
            connector,
            refresh=True,
        )

    @staticmethod
    def _normalize_columns(
        columns: Any,
    ) -> list[dict[str, Any]]:
        if columns is None:
            return []

        if isinstance(columns, dict):
            columns = [columns]

        try:
            iterable = list(columns)
        except TypeError:
            return []

        result: list[dict[str, Any]] = []

        for column in iterable:
            if isinstance(column, dict):
                result.append(dict(column))
                continue

            try:
                result.append(dict(column))
            except (TypeError, ValueError):
                result.append({"name": str(column)})

        return result

    @staticmethod
    def _safe_tables(
        connector: BaseConnector,
    ) -> list[str]:
        try:
            tables = connector.get_tables()
        except Exception as exc:
            raise RuntimeError(
                "Database schema tables could not be loaded."
            ) from exc

        if tables is None:
            return []

        if isinstance(tables, str):
            tables = [tables]

        result: list[str] = []

        for table in tables:
            value = str(table).strip()

            if value and value not in result:
                result.append(value)

        return result

    @staticmethod
    def _normalize_table_name(
        table_name: str,
    ) -> str:
        value = (
            table_name
            if isinstance(table_name, str)
            else str(table_name or "")
        ).strip()

        if not value:
            raise ValueError("table_name cannot be empty.")

        return value

    @staticmethod
    def _validate_connector(
        connector: BaseConnector,
    ) -> None:
        if connector is None:
            raise ValueError("Database connector is required.")


schema_service = SchemaService()
