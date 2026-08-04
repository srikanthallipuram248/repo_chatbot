from __future__ import annotations

import time
from typing import Any

from src.modules.databases.connectors.base_connector import (
    BaseConnector,
)


class QueryExecutor:
    """
    Executes validated SQL queries.
    """

    def execute(
        self,
        connector: BaseConnector,
        sql: str,
    ) -> dict[str, Any]:
        """
        Execute SQL and return structured result.
        """

        start_time = time.perf_counter()

        rows = connector.fetch_all(sql)

        execution_time = (
            time.perf_counter() - start_time
        ) * 1000

        columns: list[str] = []

        if rows:
            columns = list(rows[0].keys())

        return {
            "sql": sql,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "execution_time_ms": round(
                execution_time,
                2,
            ),
        }

    def execute_scalar(
        self,
        connector: BaseConnector,
        sql: str,
    ) -> Any:
        """
        Execute aggregate query.

        Example:
            SELECT COUNT(*)
            SELECT SUM(...)
        """

        row = connector.fetch_one(sql)

        if row is None:
            return None

        return next(iter(row.values()))

    def execute_single(
        self,
        connector: BaseConnector,
        sql: str,
    ) -> dict[str, Any] | None:
        """
        Return first row.
        """

        return connector.fetch_one(sql)


query_executor = QueryExecutor()