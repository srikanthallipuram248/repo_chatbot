from __future__ import annotations

import re


class QueryValidationError(Exception):
    """Raised when an unsafe SQL query is detected."""


class QueryValidator:
    """
    Validates AI-generated SQL before execution.
    Only read-only SELECT queries are allowed.
    """

    # Allowed SQL
    ALLOWED = (
        "SELECT",
        "WITH",
    )

    # Block dangerous SQL
    BLOCKED = (
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "TRUNCATE",
        "CREATE",
        "GRANT",
        "REVOKE",
        "MERGE",
        "EXEC",
        "EXECUTE",
        "CALL",
        "COPY",
        "VACUUM",
        "ANALYZE",
    )

    MAX_LIMIT = 1000

    def validate(
        self,
        sql: str,
    ) -> str:

        if not sql:
            raise QueryValidationError(
                "SQL query is empty."
            )

        sql = sql.strip()

        sql_upper = sql.upper()

        # -----------------------------------------
        # First statement must be SELECT or WITH
        # -----------------------------------------

        if not sql_upper.startswith(
            self.ALLOWED,
        ):
            raise QueryValidationError(
                "Only SELECT queries are allowed."
            )

        # -----------------------------------------
        # Prevent multiple statements
        # -----------------------------------------

        cleaned = sql.rstrip(";")

        if ";" in cleaned:
            raise QueryValidationError(
                "Multiple SQL statements are not allowed."
            )

        # -----------------------------------------
        # Block dangerous keywords
        # -----------------------------------------

        for keyword in self.BLOCKED:

            if re.search(
                rf"\b{keyword}\b",
                sql_upper,
            ):
                raise QueryValidationError(
                    f"{keyword} statements are not allowed."
                )

        # -----------------------------------------
        # Automatically apply LIMIT
        # -----------------------------------------

        if "LIMIT" not in sql_upper:
            sql = (
                sql.rstrip(";")
                + " LIMIT 100;"
            )

        # -----------------------------------------
        # Validate LIMIT value
        # -----------------------------------------

        match = re.search(
            r"LIMIT\s+(\d+)",
            sql_upper,
        )

        if match:

            limit = int(
                match.group(1),
            )

            if limit > self.MAX_LIMIT:

                raise QueryValidationError(
                    f"LIMIT cannot exceed {self.MAX_LIMIT}."
                )

        return sql


query_validator = QueryValidator()