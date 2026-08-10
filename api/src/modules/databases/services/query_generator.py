from __future__ import annotations

import json
from typing import Any

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.core.config import settings


class QueryGenerator:
    """
    Generic natural-language-to-SQL generator.

    The generator receives the database dialect and live schema from the
    application. It does not contain table names, column names, example
    questions, or database-specific business logic.

    Safety is intentionally limited to read-only query generation.
    """

    SYSTEM_PROMPT = """
You are a database query generation component inside an enterprise AI system.

Your task is to translate a user's natural-language request into one
read-only SQL statement using ONLY the supplied database schema.

You are NOT the final answer generator.

Rules:

1. Return ONLY one valid JSON object.
2. Never return Markdown.
3. Never return a fenced code block.
4. Never invent tables, columns, relationships, values, or identifiers.
5. Use ONLY tables and columns present in the supplied schema.
6. Follow the supplied SQL dialect.
7. Generate read-only SQL only.
8. Allowed statements are SELECT statements and read-only CTE statements
   beginning with WITH.
9. Never generate INSERT, UPDATE, DELETE, MERGE, DROP, ALTER, TRUNCATE,
   CREATE, GRANT, REVOKE, CALL, EXECUTE, or other mutating statements.
10. Do not generate multiple SQL statements.
11. Preserve identifiers from the schema.
12. Use appropriate joins only when the supplied schema supports them.
13. Do not fabricate relationships between tables.
14. Respect explicit filters, sorting, grouping, aggregation, and limits
   requested by the user.
15. If the user does not request a row limit, apply a reasonable limit to
   row-returning detail queries when supported by the supplied dialect.
16. Do not add an unnecessary LIMIT to aggregate or scalar queries when it
   does not improve correctness.
17. If the request cannot be answered from the supplied schema, return an
   empty SQL value and explain the limitation in `reason`.
18. Keep `reason` short and factual.

Response format:

{
    "sql": "SELECT ...",
    "reason": "short explanation"
}

For an unsupported or impossible request:

{
    "sql": "",
    "reason": "The supplied schema does not contain enough information."
}
"""

    def __init__(self) -> None:
        self.llm = ChatGroq(
            api_key=settings.ai.GROQ_API_KEY,
            model=settings.ai.GROQ_MODEL,
            temperature=0,
        )

        self.chain = (
            ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        self.SYSTEM_PROMPT,
                    ),
                    (
                        "human",
                        """
SQL Dialect

{dialect}

Database Schema

{schema}

User Request

{question}
""",
                    ),
                ]
            )
            | self.llm
            | StrOutputParser()
        )

    def generate_sql(
        self,
        question: str,
        schema: str,
        dialect: str | None = None,
    ) -> dict[str, Any]:
        """
        Generate one read-only SQL statement from the supplied schema.

        `dialect` is supplied by the database capability layer. When it is
        unavailable, the model is instructed to use portable SQL where
        possible rather than assuming a specific vendor.
        """

        normalized_question = self._normalize_text(
            question,
            "Database question",
        )

        normalized_schema = self._normalize_text(
            schema,
            "Database schema",
        )

        normalized_dialect = (
            self._normalize_text(
                dialect,
                "SQL dialect",
            )
            if dialect
            else "Use portable SQL supported by the supplied database."
        )

        response = self.chain.invoke(
            {
                "question": normalized_question,
                "schema": normalized_schema,
                "dialect": normalized_dialect,
            }
        )

        return self._parse_response(
            response,
        )

    @staticmethod
    def _normalize_text(
        value: Any,
        field_name: str,
    ) -> str:
        text = (
            value
            if isinstance(value, str)
            else str(value or "")
        ).strip()

        if not text:
            raise ValueError(
                f"{field_name} cannot be empty."
            )

        return text

    @staticmethod
    def _parse_response(
        response: Any,
    ) -> dict[str, Any]:
        text = (
            response
            if isinstance(response, str)
            else str(response or "")
        ).strip()

        if not text:
            return {
                "sql": "",
                "reason": "SQL generator returned an empty response.",
            }

        try:
            parsed = json.loads(
                text,
            )
        except (
            TypeError,
            ValueError,
        ):
            return {
                "sql": "",
                "reason": "SQL generator returned invalid JSON.",
            }

        if not isinstance(
            parsed,
            dict,
        ):
            return {
                "sql": "",
                "reason": "SQL generator returned an invalid response object.",
            }

        sql = parsed.get(
            "sql",
            "",
        )

        reason = parsed.get(
            "reason",
            "",
        )

        return {
            "sql": (
                sql.strip()
                if isinstance(sql, str)
                else ""
            ),
            "reason": (
                reason.strip()
                if isinstance(reason, str)
                else str(reason or "")
            ),
        }


query_generator = QueryGenerator()