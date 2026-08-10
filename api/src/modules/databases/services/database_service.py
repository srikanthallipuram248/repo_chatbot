from __future__ import annotations

from typing import Any

from src.modules.databases.schemas.database_query_response import (
    DatabaseQueryResponse,
)
from src.modules.databases.services.connection_service import (
    connection_service,
)
from src.modules.databases.services.insight_service import (
    insight_service,
)
from src.modules.databases.services.query_executor import (
    query_executor,
)
from src.modules.databases.services.query_generator import (
    query_generator,
)
from src.modules.databases.services.schema_service import (
    schema_service,
)
from src.modules.databases.services.visualization_service import (
    visualization_service,
)
from src.modules.databases.utils.query_validator import (
    query_validator,
)


class DatabaseService:
    """
    Generic database capability.

    The service coordinates the database pipeline but does not contain
    question-specific SQL, table names, column names, database vendors,
    or predefined user questions.

    Flow:

        user question
            ↓
        connection
            ↓
        schema
            ↓
        SQL generation
            ↓
        SQL validation
            ↓
        SQL execution
            ↓
        analysis / insights
            ↓
        visualization
            ↓
        normalized response

    Database-specific behavior belongs to the injected services:
        connection_service
        schema_service
        query_generator
        query_validator
        query_executor
        insight_service
        visualization_service
    """

    def query(
        self,
        connection_id: str,
        question: str,
    ) -> DatabaseQueryResponse:
        """
        Answer an arbitrary natural-language database question.

        `connection_id` is an application-controlled resource identifier.
        It must come from the application/request context and must not be
        inferred or fabricated from natural language.
        """

        normalized_question = self._validate_question(
            question
        )

        normalized_connection_id = (
            self._validate_connection_id(
                connection_id
            )
        )

        # --------------------------------------------------
        # Connection
        # --------------------------------------------------

        connector = connection_service.get_connection(
            normalized_connection_id,
        )

        if connector is None:
            raise ValueError(
                "Database connection could not be resolved."
            )

        # --------------------------------------------------
        # Schema
        # --------------------------------------------------

        schema_context = (
            schema_service.build_schema_context(
                connector,
            )
        )

        if not schema_context:
            raise RuntimeError(
                "Database schema could not be loaded."
            )

        # --------------------------------------------------
        # Natural language -> SQL
        # --------------------------------------------------

        generated = query_generator.generate_sql(
            question=normalized_question,
            schema=schema_context,
        )

        sql = self._extract_sql(
            generated
        )

        # --------------------------------------------------
        # SQL validation
        # --------------------------------------------------

        validated_sql = query_validator.validate(
            sql,
        )

        validated_sql = self._validate_sql(
            validated_sql
        )

        # --------------------------------------------------
        # Execute
        # --------------------------------------------------

        execution_result = query_executor.execute(
            connector,
            validated_sql,
        )

        if not isinstance(
            execution_result,
            dict,
        ):
            raise RuntimeError(
                "Database query executor returned an invalid response."
            )

        rows = execution_result.get(
            "rows",
            [],
        )

        if not isinstance(
            rows,
            list,
        ):
            rows = list(rows or [])

        # --------------------------------------------------
        # Analyze result
        # --------------------------------------------------

        insight_result = insight_service.generate(
            question=normalized_question,
            sql=validated_sql,
            rows=rows,
        )

        if not isinstance(
            insight_result,
            dict,
        ):
            raise RuntimeError(
                "Database insight service returned an invalid response."
            )

        # --------------------------------------------------
        # Visualization
        # --------------------------------------------------

        visualization = visualization_service.generate(
            question=normalized_question,
            rows=rows,
        )

        # --------------------------------------------------
        # Normalize final response
        # --------------------------------------------------

        return DatabaseQueryResponse(
            sql=str(
                execution_result.get(
                    "sql",
                    validated_sql,
                )
                or validated_sql
            ),

            rows=rows,

            total_rows=self._row_count(
                execution_result,
                rows,
            ),

            execution_time=execution_result.get(
                "execution_time_ms",
                0,
            ),

            summary=str(
                insight_result.get(
                    "summary",
                    "",
                )
                or ""
            ),

            metrics=(
                insight_result.get(
                    "metrics",
                    [],
                )
                or []
            ),

            insights=(
                insight_result.get(
                    "insights",
                    [],
                )
                or []
            ),

            visualization=visualization,

            suggested_questions=(
                insight_result.get(
                    "suggested_questions",
                    [],
                )
                or []
            ),
        )

    # ==========================================================
    # Validation / normalization
    # ==========================================================

    @staticmethod
    def _validate_question(
        question: str,
    ) -> str:
        value = (
            question
            if isinstance(question, str)
            else str(question or "")
        ).strip()

        if not value:
            raise ValueError(
                "Database question cannot be empty."
            )

        return value

    @staticmethod
    def _validate_connection_id(
        connection_id: str,
    ) -> str:
        value = (
            connection_id
            if isinstance(connection_id, str)
            else str(connection_id or "")
        ).strip()

        if not value:
            raise ValueError(
                "Database connection_id is required."
            )

        return value

    @staticmethod
    def _extract_sql(
        generated: Any,
    ) -> str:
        if isinstance(
            generated,
            str,
        ):
            sql = generated.strip()

        elif isinstance(
            generated,
            dict,
        ):
            sql = str(
                generated.get(
                    "sql",
                    "",
                )
                or ""
            ).strip()

        else:
            sql = ""

        if not sql:
            raise RuntimeError(
                "SQL generation returned no SQL statement."
            )

        return sql

    @staticmethod
    def _validate_sql(
        sql: Any,
    ) -> str:
        value = (
            sql
            if isinstance(sql, str)
            else str(sql or "")
        ).strip()

        if not value:
            raise RuntimeError(
                "SQL validation returned an empty statement."
            )

        return value

    @staticmethod
    def _row_count(
        execution_result: dict[str, Any],
        rows: list[Any],
    ) -> int:
        value = execution_result.get(
            "row_count"
        )

        if value is None:
            return len(rows)

        try:
            return int(value)
        except (
            TypeError,
            ValueError,
        ):
            return len(rows)


database_service = DatabaseService()