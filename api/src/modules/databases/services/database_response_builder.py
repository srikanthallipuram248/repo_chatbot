from __future__ import annotations

from typing import Any

from src.modules.chat.schemas.responses.chat_response import (
    ChatResponse,
    ResponseContent,
    ResponseSection,
)
from src.modules.chat.schemas.responses.response_types import (
    ResponseType,
    SectionType,
)
from src.modules.databases.schemas.database_query_response import (
    DatabaseQueryResponse,
)


class DatabaseResponseBuilder:
    """
    Convert an arbitrary DatabaseQueryResponse into the application's
    generic ChatResponse contract.

    This builder does not know table names, column names, business domains,
    or predefined database questions. It renders whatever the database
    pipeline actually returns.
    """

    def build(
        self,
        result: DatabaseQueryResponse,
    ) -> ChatResponse:
        if result is None:
            raise ValueError(
                "Database result is required."
            )

        sections = self._sections(
            result,
        )

        overview = (
            result.summary
            or self._default_summary(result)
        )

        metadata = {
            **(
                result.metadata
                if isinstance(
                    result.metadata,
                    dict,
                )
                else {}
            ),
            "database": True,
            "row_count": result.total_rows,
            "column_count": len(result.columns),
            "execution_time": result.execution_time,
        }

        # SQL is retained as structured metadata rather than being forced
        # into every natural-language answer.
        if result.sql:
            metadata["generated_sql"] = result.sql

        return ChatResponse(
            answer=self._answer_text(
                result,
            ),
            content=ResponseContent(
                title="Database Result",
                overview=overview,
                sections=sections,
                key_takeaways=result.insights,
            ),
            sources=[],
            documents_found=False,
            response_type=ResponseType.GENERAL,
            actions=[],
            metadata=metadata,
        )

    # ==========================================================
    # Sections
    # ==========================================================

    @classmethod
    def _sections(
        cls,
        result: DatabaseQueryResponse,
    ) -> list[ResponseSection]:
        sections: list[ResponseSection] = []

        if result.rows:
            sections.append(
                ResponseSection(
                    title="Results",
                    type=SectionType.TABLE,
                    table=result.rows,
                )
            )

        if result.metrics:
            sections.append(
                ResponseSection(
                    title="Metrics",
                    type=SectionType.CARDS,
                    items=[
                        cls._metric_text(metric)
                        for metric in result.metrics
                    ],
                )
            )

        if result.insights:
            sections.append(
                ResponseSection(
                    title="Insights",
                    type=SectionType.BULLETS,
                    items=[
                        str(item)
                        for item in result.insights
                        if item is not None
                    ],
                )
            )

        if result.visualization:
            sections.append(
                ResponseSection(
                    title="Visualization",
                    type=SectionType.CARDS,
                    items=[
                        cls._visualization_text(
                            result.visualization,
                        )
                    ],
                )
            )

        return sections

    # ==========================================================
    # Answer
    # ==========================================================

    @staticmethod
    def _answer_text(
        result: DatabaseQueryResponse,
    ) -> str:
        if result.summary:
            return result.summary

        if result.total_rows == 0:
            return "The query returned no rows."

        return (
            f"The query returned "
            f"{result.total_rows} row(s)."
        )

    @staticmethod
    def _default_summary(
        result: DatabaseQueryResponse,
    ) -> str:
        if result.total_rows == 0:
            return "The query returned no rows."

        return (
            f"The query returned "
            f"{result.total_rows} row(s)."
        )

    # ==========================================================
    # Formatting
    # ==========================================================

    @staticmethod
    def _metric_text(
        metric: Any,
    ) -> str:
        if not isinstance(
            metric,
            dict,
        ):
            return str(metric)

        label = metric.get(
            "label",
            metric.get(
                "key",
                "Metric",
            ),
        )

        value = metric.get(
            "value",
        )

        return f"{label}: {value}"

    @staticmethod
    def _visualization_text(
        visualization: dict[str, Any],
    ) -> str:
        chart_type = visualization.get(
            "type",
            "table",
        )

        return (
            f"Visualization available: "
            f"{chart_type}."
        )


database_response_builder = DatabaseResponseBuilder()