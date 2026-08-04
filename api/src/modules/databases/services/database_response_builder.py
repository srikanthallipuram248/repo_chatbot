from __future__ import annotations

from src.modules.chat.schemas.responses.chat_response import (
    ChatResponse,
)

from src.modules.databases.schemas.database_query_response import (
    DatabaseQueryResponse,
)


class DatabaseResponseBuilder:
    """
    Converts DatabaseQueryResponse into ChatResponse.
    """

    def build(
        self,
        result: DatabaseQueryResponse,
    ) -> ChatResponse:

        markdown = ""

        # ---------------------------------------------------
        # SQL
        # ---------------------------------------------------

        markdown += "## Generated SQL\n\n"

        markdown += "```sql\n"

        markdown += result.sql.strip()

        markdown += "\n```\n\n"

        # ---------------------------------------------------
        # Table
        # ---------------------------------------------------

        if result.rows:

            headers = list(result.rows[0].keys())

            markdown += "| " + " | ".join(headers) + " |\n"

            markdown += "|"

            markdown += "|".join(
                ["---"] * len(headers)
            )

            markdown += "|\n"

            for row in result.rows:

                markdown += "| "

                markdown += " | ".join(
                    str(row[h])
                    for h in headers
                )

                markdown += " |\n"

        else:

            markdown += "No rows returned."

        return ChatResponse(

            answer=markdown,

            response_type="database",

            summary=result.summary,

            metrics=result.metrics,

            insights=result.insights,

            visualization=result.visualization,

            suggestedQuestions=result.suggested_questions,

            sources=[],

            actions=[],

            documents_found=False,

            message_metadata={
                "generated_sql": result.sql,
                "execution_time": result.execution_time,
                "database": True,
            },
        )


database_response_builder = (
    DatabaseResponseBuilder()
)