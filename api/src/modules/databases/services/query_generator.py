from __future__ import annotations

import json

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.core.config import AISettings


class QueryGenerator:
    """
    Converts Natural Language into PostgreSQL SQL.

    This service generates ONLY read-only SQL queries.
    """

    SYSTEM_PROMPT = """
You are an expert PostgreSQL SQL Engineer.

Your task is to convert natural language into PostgreSQL SQL.

Rules:

1. Return ONLY valid JSON.
2. Never explain.
3. Never use markdown.
4. Never use ```sql```.
5. Never generate INSERT.
6. Never generate UPDATE.
7. Never generate DELETE.
8. Never generate DROP.
9. Never generate ALTER.
10. Never generate TRUNCATE.
11. Never generate CREATE.
12. Generate ONLY SELECT statements.
13. Always use PostgreSQL syntax.
14. Only use tables and columns from the schema.
15. Add LIMIT 100 if user didn't specify one.

Response format:

{
    "sql":"SELECT ...",
    "reason":"short explanation"
}
"""

    def __init__(self) -> None:

        self.llm = ChatGroq(
            api_key=AISettings.GROQ_API_KEY,
            model=AISettings.GROQ_MODEL,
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
Database Schema

{schema}

User Question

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
    ) -> dict:

        response = self.chain.invoke(
            {
                "question": question,
                "schema": schema,
            }
        )

        response = response.strip()

        try:
            return json.loads(response)

        except Exception:
            return {
                "sql": "",
                "reason": response,
            }


query_generator = QueryGenerator()