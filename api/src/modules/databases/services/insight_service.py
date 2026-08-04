from __future__ import annotations

from typing import Any


class InsightService:
    """
    Generates UI-friendly insights from database query results.
    """

    def generate(
        self,
        *,
        question: str,
        sql: str,
        rows: list[dict[str, Any]],
    ) -> dict[str, Any]:

        total_rows = len(rows)

        summary = (
            f"Retrieved {total_rows} row(s) from the database."
        )

        metrics = [
            {
                "label": "Rows Returned",
                "value": total_rows,
            },
            {
                "label": "Query Type",
                "value": "SELECT",
            },
        ]

        insights: list[str] = []

        if total_rows == 0:

            insights.append(
                "No matching records were found."
            )

        else:

            insights.append(
                f"Successfully retrieved {total_rows} records."
            )

            if total_rows == 1:
                insights.append(
                    "The query returned a single matching record."
                )

            if total_rows > 10:
                insights.append(
                    "Only a subset of records may be displayed in the UI."
                )

        suggested_questions = [
            "Show top 10 rows",
            "Summarize this data",
            "Create a chart",
            "Show total count",
        ]

        return {
            "summary": summary,
            "metrics": metrics,
            "insights": insights,
            "suggested_questions": suggested_questions,
        }


insight_service = InsightService()