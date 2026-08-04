from __future__ import annotations

from typing import Any


class VisualizationService:
    """
    Automatically generates visualization metadata
    from SQL query results.
    """

    def generate(
        self,
        *,
        question: str,
        rows: list[dict[str, Any]],
    ) -> dict[str, Any] | None:

        if not rows:
            return None

        columns = list(rows[0].keys())

        question_lower = question.lower()

        # ============================================
        # Table
        # ============================================

        if len(columns) > 4:

            return {
                "type": "table",
                "title": "Query Result",
                "columns": columns,
                "rows": rows,
            }

        # ============================================
        # Line Chart
        # ============================================

        if any(
            word in question_lower
            for word in [
                "monthly",
                "daily",
                "weekly",
                "yearly",
                "trend",
                "over time",
            ]
        ):

            return {
                "type": "line",
                "title": "Trend Analysis",
                "xKey": columns[0],
                "yKey": columns[-1],
                "data": rows,
            }

        # ============================================
        # Pie Chart
        # ============================================

        if any(
            word in question_lower
            for word in [
                "distribution",
                "percentage",
                "share",
                "category",
            ]
        ):

            return {
                "type": "pie",
                "title": "Distribution",
                "nameKey": columns[0],
                "valueKey": columns[-1],
                "data": rows,
            }

        # ============================================
        # Bar Chart
        # ============================================

        return {
            "type": "bar",
            "title": "Analysis",
            "xKey": columns[0],
            "yKey": columns[-1],
            "data": rows,
        }


visualization_service = VisualizationService()