from __future__ import annotations

from typing import Any

from src.modules.databases.connectors.base_connector import (
    BaseConnector,
)


class SchemaService:
    """
    Reads and caches database schema.
    """

    def __init__(self) -> None:
        self._schema_cache: dict[
            str,
            dict[str, Any],
        ] = {}

    # =====================================================
    # Load Complete Schema
    # =====================================================

    def load_schema(
        self,
        connector: BaseConnector,
    ) -> dict[str, Any]:
        """
        Load all tables and columns.
        """

        cache_key = id(connector)

        if cache_key in self._schema_cache:
            return self._schema_cache[
                cache_key
            ]

        schema: dict[str, Any] = {}

        tables = connector.get_tables()

        for table in tables:
            schema[table] = connector.get_table_schema(
                table,
            )

        self._schema_cache[
            cache_key
        ] = schema

        return schema

    # =====================================================
    # Get Tables
    # =====================================================

    def get_tables(
        self,
        connector: BaseConnector,
    ) -> list[str]:
        return connector.get_tables()

    # =====================================================
    # Get Table Schema
    # =====================================================

    def get_table_schema(
        self,
        connector: BaseConnector,
        table_name: str,
    ) -> list[dict[str, Any]]:
        return connector.get_table_schema(
            table_name,
        )

    # =====================================================
    # Clear Cache
    # =====================================================

    def clear_cache(self) -> None:
        self._schema_cache.clear()

    # =====================================================
    # Build LLM Context
    # =====================================================

    def build_schema_context(
        self,
        connector: BaseConnector,
    ) -> str:
        """
        Converts schema into LLM-friendly text.
        """

        schema = self.load_schema(
            connector,
        )

        lines: list[str] = []

        lines.append(
            "Database Schema"
        )

        lines.append("")

        for table_name, columns in schema.items():

            lines.append(
                f"Table: {table_name}"
            )

            for column in columns:

                nullable = (
                    "NULL"
                    if column.get(
                        "nullable",
                        False,
                    )
                    else "NOT NULL"
                )

                lines.append(
                    f"  - {column['name']} ({column['type']}) {nullable}"
                )

            lines.append("")

        return "\n".join(lines)

    # =====================================================
    # Refresh Schema
    # =====================================================

    def refresh_schema(
        self,
        connector: BaseConnector,
    ) -> dict[str, Any]:

        cache_key = id(connector)

        if cache_key in self._schema_cache:
            del self._schema_cache[
                cache_key
            ]

        return self.load_schema(
            connector,
        )


schema_service = SchemaService()