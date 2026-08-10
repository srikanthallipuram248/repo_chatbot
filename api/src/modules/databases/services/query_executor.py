from __future__ import annotations

import time
from typing import Any

from src.modules.databases.connectors.base_connector import (
    BaseConnector,
)


class QueryExecutionError(RuntimeError):
    """Raised when a validated query cannot be executed."""


class QueryExecutor:
    """
    Execute application-approved read-only SQL.

    This class is intentionally database-agnostic. The connector owns
    database-driver behavior while this service owns result normalization,
    timing, and execution errors.

    Validation remains a separate responsibility and must happen before
    this executor is called.
    """

    def execute(
        self,
        connector: BaseConnector,
        sql: str,
    ) -> dict[str, Any]:
        """
        Execute SQL and return a normalized result.

        The connector is expected to expose the common BaseConnector
        interface. No table, column, vendor, or question is assumed.
        """

        query = self._validate_input(
            connector=connector,
            sql=sql,
        )

        started = time.perf_counter()

        try:
            rows = connector.fetch_all(
                query,
            )
        except Exception as exc:
            raise QueryExecutionError(
                self._format_error(exc)
            ) from exc

        elapsed_ms = (
            time.perf_counter() - started
        ) * 1000

        normalized_rows = self._normalize_rows(
            rows,
        )

        columns = self._columns(
            normalized_rows,
        )

        return {
            "sql": query,
            "columns": columns,
            "rows": normalized_rows,
            "row_count": len(normalized_rows),
            "execution_time_ms": round(
                elapsed_ms,
                2,
            ),
        }

    def execute_scalar(
        self,
        connector: BaseConnector,
        sql: str,
    ) -> Any:
        """
        Execute a query expected to return a scalar value.

        This method does not assume what the scalar represents. It can be
        a count, sum, average, identifier, status, or any other value.
        """

        query = self._validate_input(
            connector=connector,
            sql=sql,
        )

        try:
            row = connector.fetch_one(
                query,
            )
        except Exception as exc:
            raise QueryExecutionError(
                self._format_error(exc)
            ) from exc

        if row is None:
            return None

        if isinstance(
            row,
            dict,
        ):
            return next(
                iter(row.values()),
                None,
            )

        try:
            return row[0]
        except (
            IndexError,
            KeyError,
            TypeError,
        ):
            return row

    def execute_single(
        self,
        connector: BaseConnector,
        sql: str,
    ) -> dict[str, Any] | None:
        """
        Return the first result row without assuming its shape.
        """

        query = self._validate_input(
            connector=connector,
            sql=sql,
        )

        try:
            row = connector.fetch_one(
                query,
            )
        except Exception as exc:
            raise QueryExecutionError(
                self._format_error(exc)
            ) from exc

        if row is None:
            return None

        if isinstance(
            row,
            dict,
        ):
            return dict(row)

        try:
            return dict(row)
        except (
            TypeError,
            ValueError,
        ):
            return {
                "value": row,
            }

    # ==========================================================
    # Validation
    # ==========================================================

    @staticmethod
    def _validate_input(
        *,
        connector: BaseConnector,
        sql: str,
    ) -> str:
        if connector is None:
            raise QueryExecutionError(
                "Database connector is required."
            )

        if not isinstance(
            sql,
            str,
        ) or not sql.strip():
            raise QueryExecutionError(
                "SQL query is required."
            )

        return sql.strip()

    # ==========================================================
    # Result normalization
    # ==========================================================

    @staticmethod
    def _normalize_rows(
        rows: Any,
    ) -> list[dict[str, Any]]:
        if rows is None:
            return []

        if isinstance(
            rows,
            dict,
        ):
            return [dict(rows)]

        try:
            iterable = list(rows)
        except TypeError:
            return [
                {
                    "value": rows,
                }
            ]

        normalized: list[dict[str, Any]] = []

        for row in iterable:
            if isinstance(
                row,
                dict,
            ):
                normalized.append(
                    dict(row)
                )
                continue

            try:
                normalized.append(
                    dict(row)
                )
            except (
                TypeError,
                ValueError,
            ):
                normalized.append(
                    {
                        "value": row,
                    }
                )

        return normalized

    @staticmethod
    def _columns(
        rows: list[dict[str, Any]],
    ) -> list[str]:
        if not rows:
            return []

        columns: list[str] = []

        for row in rows:
            for key in row:
                key = str(key)

                if key not in columns:
                    columns.append(key)

        return columns

    @staticmethod
    def _format_error(
        error: Exception,
    ) -> str:
        message = str(error).strip()

        return (
            message
            if message
            else error.__class__.__name__
        )


query_executor = QueryExecutor()