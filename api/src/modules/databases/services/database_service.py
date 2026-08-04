from __future__ import annotations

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
    Enterprise Database AI Service.

    Flow

        Question
            │
            ▼
        Load Schema
            │
            ▼
        Generate SQL
            │
            ▼
        Validate SQL
            │
            ▼
        Execute SQL
            │
            ▼
        Generate Insights
            │
            ▼
        Generate Visualization
            │
            ▼
        Build Response
    """

    def query(
        self,
        connection_id: str,
        question: str,
    ) -> DatabaseQueryResponse:

        # ==================================================
        # Connection
        # ==================================================

        connector = connection_service.get_connection(
            connection_id,
        )

        # ==================================================
        # Load Schema
        # ==================================================

        schema_context = (
            schema_service.build_schema_context(
                connector,
            )
        )

        # ==================================================
        # Generate SQL
        # ==================================================

        generated = query_generator.generate_sql(
            question=question,
            schema=schema_context,
        )

        sql = generated.get(
            "sql",
            "",
        )

        # ==================================================
        # Validate SQL
        # ==================================================

        validated_sql = query_validator.validate(
            sql,
        )

        # ==================================================
        # Execute SQL
        # ==================================================

        execution_result = query_executor.execute(
            connector,
            validated_sql,
        )

        # ==================================================
        # Generate Insights
        # ==================================================

        insight_result = insight_service.generate(
            question=question,
            sql=validated_sql,
            rows=execution_result["rows"],
        )

        # ==================================================
        # Generate Visualization
        # ==================================================

        visualization = (
            visualization_service.generate(
                question=question,
                rows=execution_result["rows"],
            )
        )

        # ==================================================
        # Build Response
        # ==================================================

        return DatabaseQueryResponse(
            sql=execution_result["sql"],

            rows=execution_result["rows"],

            total_rows=execution_result[
                "row_count"
            ],

            execution_time=execution_result[
                "execution_time_ms"
            ],

            summary=insight_result["summary"],

            metrics=insight_result["metrics"],

            insights=insight_result["insights"],

            visualization=visualization,

            suggested_questions=insight_result[
                "suggested_questions"
            ],
        )


database_service = DatabaseService()