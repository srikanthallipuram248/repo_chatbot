from __future__ import annotations

from collections import Counter
from math import isfinite
from statistics import mean
from typing import Any


class InsightService:
    """
    Generate provider-independent insights from arbitrary query results.

    The service does not know table names, column names, business domains,
    question types, or expected result shapes. It derives observations from
    the actual rows returned by the database.
    """

    def generate(
        self,
        *,
        question: str,
        sql: str,
        rows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        normalized_rows = self._normalize_rows(rows)
        columns = self._columns(normalized_rows)

        total_rows = len(normalized_rows)

        column_profiles = self._profile_columns(
            normalized_rows,
            columns,
        )

        metrics = self._metrics(
            total_rows=total_rows,
            columns=columns,
            profiles=column_profiles,
        )

        insights = self._insights(
            total_rows=total_rows,
            columns=columns,
            profiles=column_profiles,
        )

        return {
            "summary": self._summary(
                total_rows=total_rows,
                column_count=len(columns),
            ),
            "metrics": metrics,
            "insights": insights,
            "result": {
                "row_count": total_rows,
                "column_count": len(columns),
                "columns": columns,
            },
            "column_profiles": column_profiles,
            "suggested_questions": self._suggested_questions(
                columns=columns,
                profiles=column_profiles,
                total_rows=total_rows,
            ),
        }

    # ==========================================================
    # Summary
    # ==========================================================

    @staticmethod
    def _summary(
        *,
        total_rows: int,
        column_count: int,
    ) -> str:
        if total_rows == 0:
            return "The query returned no rows."

        return (
            f"The query returned {total_rows} row(s) "
            f"across {column_count} column(s)."
        )

    # ==========================================================
    # Metrics
    # ==========================================================

    @staticmethod
    def _metrics(
        *,
        total_rows: int,
        columns: list[str],
        profiles: dict[str, dict[str, Any]],
    ) -> list[dict[str, Any]]:
        metrics: list[dict[str, Any]] = [
            {
                "key": "row_count",
                "label": "Rows Returned",
                "value": total_rows,
            },
            {
                "key": "column_count",
                "label": "Columns Returned",
                "value": len(columns),
            },
        ]

        for column in columns:
            profile = profiles[column]

            if profile["numeric_count"] == 0:
                continue

            metrics.append(
                {
                    "key": f"numeric:{column}",
                    "label": column,
                    "value": {
                        "count": profile["numeric_count"],
                        "min": profile["min"],
                        "max": profile["max"],
                        "average": profile["average"],
                    },
                }
            )

        return metrics

    # ==========================================================
    # Insights
    # ==========================================================

    @staticmethod
    def _insights(
        *,
        total_rows: int,
        columns: list[str],
        profiles: dict[str, dict[str, Any]],
    ) -> list[str]:
        if not total_rows:
            return []

        insights: list[str] = []

        for column in columns:
            profile = profiles[column]

            null_count = profile["null_count"]

            if null_count:
                insights.append(
                    f"Column '{column}' contains "
                    f"{null_count} null or missing value(s)."
                )

            if profile["numeric_count"]:
                insights.append(
                    f"Column '{column}' has numeric values "
                    f"ranging from {profile['min']} to {profile['max']}."
                )

            unique_count = profile["unique_count"]

            if unique_count == 1:
                insights.append(
                    f"Column '{column}' contains one unique value "
                    "in the returned result."
                )

            if (
                profile["value_count"] > 0
                and unique_count == profile["value_count"]
            ):
                insights.append(
                    f"Column '{column}' contains unique values "
                    "across the returned rows."
                )

        return insights

    # ==========================================================
    # Suggested Questions
    # ==========================================================

    @staticmethod
    def _suggested_questions(
        *,
        columns: list[str],
        profiles: dict[str, dict[str, Any]],
        total_rows: int,
    ) -> list[str]:
        """
        Produce generic follow-up questions from the returned result.

        Suggestions are derived only from the actual result shape.
        No business domain, table name, or user question is assumed.
        """

        if not total_rows:
            return []

        suggestions: list[str] = []

        if columns:
            suggestions.append(
                "Show the returned results in more detail."
            )

        numeric_columns = [
            column
            for column in columns
            if profiles.get(column, {}).get("numeric_count", 0) > 0
        ]

        if numeric_columns:
            suggestions.append(
                "Summarize the numeric values in the result."
            )

        if len(columns) > 1:
            suggestions.append(
                "Compare the returned columns."
            )

        if len(suggestions) < 3 and columns:
            suggestions.append(
                "Explain the main patterns in the returned data."
            )

        return suggestions[:3]

    # ==========================================================
    # Column Profiling
    # ==========================================================

    @classmethod
    def _profile_columns(
        cls,
        rows: list[dict[str, Any]],
        columns: list[str],
    ) -> dict[str, dict[str, Any]]:
        return {
            column: cls._profile_column(
                rows,
                column,
            )
            for column in columns
        }

    @classmethod
    def _profile_column(
        cls,
        rows: list[dict[str, Any]],
        column: str,
    ) -> dict[str, Any]:
        values = [
            row.get(column)
            for row in rows
        ]

        non_null = [
            value
            for value in values
            if value is not None
        ]

        numeric_values = [
            float(value)
            for value in non_null
            if cls._is_numeric(value)
        ]

        # Keep integer-valued numbers as integers in simple result
        # metadata where possible.
        normalized_numeric = [
            cls._restore_number_type(value)
            for value in numeric_values
        ]

        average = (
            cls._restore_number_type(
                mean(numeric_values)
            )
            if numeric_values
            else None
        )

        return {
            "value_count": len(non_null),
            "null_count": len(values) - len(non_null),
            "unique_count": cls._unique_count(non_null),
            "numeric_count": len(normalized_numeric),
            "min": (
                min(normalized_numeric)
                if normalized_numeric
                else None
            ),
            "max": (
                max(normalized_numeric)
                if normalized_numeric
                else None
            ),
            "average": average,
        }

    # ==========================================================
    # Helpers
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

        normalized: list[dict[str, Any]] = []

        for row in iterable:
            if isinstance(row, dict):
                normalized.append(dict(row))
                continue

            try:
                normalized.append(dict(row))
            except (TypeError, ValueError):
                normalized.append({"value": row})

        return normalized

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
    def _is_numeric(
        value: Any,
    ) -> bool:
        if isinstance(value, bool):
            return False

        if isinstance(value, (int, float)):
            return (
                isfinite(float(value))
                if isinstance(value, float)
                else True
            )

        return False

    @staticmethod
    def _restore_number_type(
        value: float,
    ) -> int | float:
        if value.is_integer():
            return int(value)

        return value

    @staticmethod
    def _unique_count(
        values: list[Any],
    ) -> int:
        try:
            return len(set(values))
        except TypeError:
            # Handle unhashable database values without assuming their
            # concrete application type.
            unique: list[Any] = []

            for value in values:
                if not any(
                    value == existing
                    for existing in unique
                ):
                    unique.append(value)

            return len(unique)


insight_service = InsightService()