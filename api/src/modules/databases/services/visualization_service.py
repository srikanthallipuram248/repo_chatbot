from __future__ import annotations

from datetime import date, datetime
from typing import Any


class VisualizationService:
    """
    Generate visualization metadata from arbitrary tabular results.

    Visualization is inferred from the returned data rather than from
    question-specific keywords, table names, or business-domain fields.

    The service returns metadata only. Rendering remains a frontend concern.
    """

    def generate(
        self,
        *,
        question: str,
        rows: list[dict[str, Any]],
    ) -> dict[str, Any] | None:
        normalized_rows = self._normalize_rows(rows)

        if not normalized_rows:
            return None

        columns = self._columns(normalized_rows)

        if not columns:
            return None

        profiles = {
            column: self._profile_column(
                normalized_rows,
                column,
            )
            for column in columns
        }

        numeric_columns = [
            column
            for column in columns
            if profiles[column]["numeric"]
        ]

        temporal_columns = [
            column
            for column in columns
            if profiles[column]["temporal"]
        ]

        categorical_columns = [
            column
            for column in columns
            if profiles[column]["categorical"]
        ]

        # A result with no meaningful numeric dimension is most useful
        # as a table.
        if not numeric_columns:
            return self._table(
                columns,
                normalized_rows,
            )

        # A temporal dimension + numeric dimension naturally represents
        # a trend without relying on words in the user's question.
        if temporal_columns:
            x_key = temporal_columns[0]
            y_key = self._best_numeric_column(
                numeric_columns,
                profiles,
            )

            return self._chart(
                chart_type="line",
                title="Query Results",
                x_key=x_key,
                y_key=y_key,
                rows=normalized_rows,
            )

        # A low-cardinality categorical dimension + numeric dimension
        # is suitable for a categorical comparison.
        if categorical_columns:
            x_key = self._best_category_column(
                categorical_columns,
                profiles,
            )

            y_key = self._best_numeric_column(
                numeric_columns,
                profiles,
            )

            if (
                profiles[x_key]["unique_count"]
                <= self._category_cardinality_limit(
                    len(normalized_rows)
                )
            ):
                return self._chart(
                    chart_type="bar",
                    title="Query Results",
                    x_key=x_key,
                    y_key=y_key,
                    rows=normalized_rows,
                )

        # Multiple numeric dimensions can be compared as a bar chart.
        if len(numeric_columns) >= 2:
            return {
                "type": "bar",
                "title": "Query Results",
                "xKey": numeric_columns[0],
                "yKey": numeric_columns[1],
                "data": normalized_rows,
                "columns": columns,
            }

        return self._table(
            columns,
            normalized_rows,
        )

    # ==========================================================
    # Table
    # ==========================================================

    @staticmethod
    def _table(
        columns: list[str],
        rows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        return {
            "type": "table",
            "title": "Query Results",
            "columns": columns,
            "rows": rows,
        }

    # ==========================================================
    # Chart
    # ==========================================================

    @staticmethod
    def _chart(
        *,
        chart_type: str,
        title: str,
        x_key: str,
        y_key: str,
        rows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        return {
            "type": chart_type,
            "title": title,
            "xKey": x_key,
            "yKey": y_key,
            "data": rows,
        }

    # ==========================================================
    # Column Profiling
    # ==========================================================

    @classmethod
    def _profile_column(
        cls,
        rows: list[dict[str, Any]],
        column: str,
    ) -> dict[str, Any]:
        values = [
            row.get(column)
            for row in rows
            if row.get(column) is not None
        ]

        numeric_values = [
            value
            for value in values
            if cls._is_numeric(value)
        ]

        temporal_values = [
            value
            for value in values
            if cls._is_temporal(value)
        ]

        unique_count = cls._unique_count(
            values,
        )

        return {
            "value_count": len(values),
            "null_count": len(rows) - len(values),
            "unique_count": unique_count,
            "numeric": bool(values)
            and len(numeric_values) == len(values),
            "temporal": bool(values)
            and len(temporal_values) == len(values),
            "categorical": (
                bool(values)
                and not numeric_values
                and not temporal_values
            ),
        }

    # ==========================================================
    # Selection
    # ==========================================================

    @staticmethod
    def _best_numeric_column(
        columns: list[str],
        profiles: dict[str, dict[str, Any]],
    ) -> str:
        return max(
            columns,
            key=lambda column: (
                profiles[column]["value_count"],
                -profiles[column]["null_count"],
            ),
        )

    @staticmethod
    def _best_category_column(
        columns: list[str],
        profiles: dict[str, dict[str, Any]],
    ) -> str:
        return min(
            columns,
            key=lambda column: (
                profiles[column]["unique_count"],
                profiles[column]["null_count"],
            ),
        )

    @staticmethod
    def _category_cardinality_limit(
        row_count: int,
    ) -> int:
        # Keep the chart readable while deriving the threshold from
        # the result size rather than from a business-specific field.
        return max(
            2,
            min(
                20,
                row_count // 2,
            ),
        )

    # ==========================================================
    # Type Detection
    # ==========================================================

    @staticmethod
    def _is_numeric(
        value: Any,
    ) -> bool:
        if isinstance(value, bool):
            return False

        return isinstance(
            value,
            (int, float),
        )

    @staticmethod
    def _is_temporal(
        value: Any,
    ) -> bool:
        if isinstance(
            value,
            (datetime, date),
        ):
            return True

        if not isinstance(
            value,
            str,
        ):
            return False

        text = value.strip()

        if not text:
            return False

        # ISO-like database values are commonly returned as strings by
        # connectors. This does not depend on a particular column name.
        try:
            datetime.fromisoformat(
                text.replace(
                    "Z",
                    "+00:00",
                )
            )
            return True
        except ValueError:
            pass

        try:
            date.fromisoformat(text)
            return True
        except ValueError:
            return False

    # ==========================================================
    # General Helpers
    # ==========================================================

    @staticmethod
    def _normalize_rows(
        rows: Any,
    ) -> list[dict[str, Any]]:
        if rows is None:
            return []

        if isinstance(rows, dict):
            return [dict(rows)]

        try:
            iterable = list(rows)
        except TypeError:
            return []

        result: list[dict[str, Any]] = []

        for row in iterable:
            if isinstance(row, dict):
                result.append(dict(row))
                continue

            try:
                result.append(dict(row))
            except (
                TypeError,
                ValueError,
            ):
                result.append({"value": row})

        return result

    @staticmethod
    def _columns(
        rows: list[dict[str, Any]],
    ) -> list[str]:
        columns: list[str] = []

        for row in rows:
            for key in row:
                name = str(key)

                if name not in columns:
                    columns.append(name)

        return columns

    @staticmethod
    def _unique_count(
        values: list[Any],
    ) -> int:
        try:
            return len(set(values))
        except TypeError:
            unique: list[Any] = []

            for value in values:
                if not any(
                    value == existing
                    for existing in unique
                ):
                    unique.append(value)

            return len(unique)


visualization_service = VisualizationService()