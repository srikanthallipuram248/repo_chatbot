from __future__ import annotations

import re


class QueryValidationError(Exception):
    """Raised when a database query violates the read-only policy."""


class QueryValidator:
    """
    Validate generated database queries before execution.

    The validator is intentionally database-dialect independent. It enforces
    the application's execution policy rather than trying to fully parse SQL.

    Policy:
        - one statement only
        - read-only statements only
        - SELECT or WITH ... SELECT
        - no mutating/admin statements
        - bounded row-returning queries
    """

    ALLOWED_START = (
        "SELECT",
        "WITH",
    )

    BLOCKED_KEYWORDS = frozenset(
        {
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
            "COMMENT",
            "REINDEX",
            "REFRESH",
            "ATTACH",
            "DETACH",
        }
    )

    DEFAULT_MAX_LIMIT = 100
    MAX_LIMIT = 1000

    def validate(
        self,
        sql: str,
        *,
        max_limit: int | None = None,
    ) -> str:
        """
        Validate and normalize a generated read-only SQL statement.

        `max_limit` is application-controlled. It is never inferred from
        natural language.
        """

        query = self._normalize_sql(
            sql,
        )

        self._validate_statement_shape(
            query,
        )

        self._validate_single_statement(
            query,
        )

        self._validate_blocked_operations(
            query,
        )

        effective_max_limit = self._resolve_max_limit(
            max_limit,
        )

        query = self._apply_row_limit(
            query,
            max_limit=effective_max_limit,
        )

        self._validate_limit(
            query,
            max_limit=effective_max_limit,
        )

        return query

    # ==========================================================
    # Normalization
    # ==========================================================

    @staticmethod
    def _normalize_sql(
        sql: str,
    ) -> str:
        if not isinstance(
            sql,
            str,
        ):
            raise QueryValidationError(
                "SQL query must be a string."
            )

        query = sql.strip()

        if not query:
            raise QueryValidationError(
                "SQL query is empty."
            )

        # Remove an optional terminal semicolon. A semicolon anywhere
        # else is rejected by the single-statement check.
        return query.rstrip(";").strip()

    # ==========================================================
    # Statement Shape
    # ==========================================================

    @classmethod
    def _validate_statement_shape(
        cls,
        sql: str,
    ) -> None:
        first_keyword = cls._first_keyword(
            sql,
        )

        if first_keyword not in cls.ALLOWED_START:
            raise QueryValidationError(
                "Only read-only SELECT queries are allowed."
            )

        # WITH may contain data-changing CTEs in some dialects. Since
        # the validator is dialect-independent, inspect the statement
        # for blocked operations as an additional safety boundary.
        if first_keyword == "WITH":
            normalized = cls._strip_literals_and_comments(
                sql,
            ).upper()

            if not re.search(
                r"\bSELECT\b",
                normalized,
            ):
                raise QueryValidationError(
                    "WITH statements must contain a SELECT query."
                )

    @staticmethod
    def _first_keyword(
        sql: str,
    ) -> str:
        cleaned = QueryValidator._strip_literals_and_comments(
            sql,
        )

        match = re.match(
            r"^\s*([A-Za-z_]+)",
            cleaned,
        )

        return (
            match.group(1).upper()
            if match
            else ""
        )

    # ==========================================================
    # Statement Count
    # ==========================================================

    @classmethod
    def _validate_single_statement(
        cls,
        sql: str,
    ) -> None:
        cleaned = cls._strip_literals_and_comments(
            sql,
        )

        if ";" in cleaned:
            raise QueryValidationError(
                "Multiple SQL statements are not allowed."
            )

    # ==========================================================
    # Mutating Operations
    # ==========================================================

    @classmethod
    def _validate_blocked_operations(
        cls,
        sql: str,
    ) -> None:
        cleaned = cls._strip_literals_and_comments(
            sql,
        ).upper()

        for keyword in cls.BLOCKED_KEYWORDS:
            if re.search(
                rf"\b{re.escape(keyword)}\b",
                cleaned,
            ):
                raise QueryValidationError(
                    f"{keyword} statements are not allowed."
                )

    # ==========================================================
    # Limits
    # ==========================================================

    @classmethod
    def _resolve_max_limit(
        cls,
        value: int | None,
    ) -> int:
        if value is None:
            return cls.DEFAULT_MAX_LIMIT

        try:
            limit = int(value)
        except (
            TypeError,
            ValueError,
        ) as exc:
            raise QueryValidationError(
                "max_limit must be an integer."
            ) from exc

        if limit <= 0:
            raise QueryValidationError(
                "max_limit must be greater than zero."
            )

        return min(
            limit,
            cls.MAX_LIMIT,
        )

    @classmethod
    def _apply_row_limit(
        cls,
        sql: str,
        *,
        max_limit: int,
    ) -> str:
        normalized = cls._strip_literals_and_comments(
            sql,
        ).upper()

        # Aggregate/scalar queries do not need an artificial LIMIT.
        if cls._is_non_row_query(
            normalized,
        ):
            return sql + ";"

        if re.search(
            r"\bLIMIT\s+\d+\b",
            normalized,
        ):
            return sql + ";"

        # Do not silently inject LIMIT into locking or dialect-specific
        # constructs where the caller should control execution semantics.
        if re.search(
            r"\bFOR\s+(UPDATE|SHARE|NO\s+KEY\s+UPDATE|NO\s+KEY\s+SHARE)\b",
            normalized,
        ):
            return sql + ";"

        return (
            sql.rstrip(";").rstrip()
            + f" LIMIT {max_limit};"
        )

    @staticmethod
    def _is_non_row_query(
        normalized_sql: str,
    ) -> bool:
        """
        Detect common scalar/aggregate query shapes.

        This is deliberately conservative. Returning False simply causes
        a safe row limit to be applied.
        """

        stripped = normalized_sql.strip()

        # EXPLAIN is intentionally not allowed by the read-only policy.
        if stripped.startswith(
            (
                "SELECT COUNT(",
                "SELECT SUM(",
                "SELECT AVG(",
                "SELECT MIN(",
                "SELECT MAX(",
            )
        ):
            return True

        return False

    @classmethod
    def _validate_limit(
        cls,
        sql: str,
        *,
        max_limit: int,
    ) -> None:
        match = re.search(
            r"\bLIMIT\s+(\d+)\b",
            cls._strip_literals_and_comments(
                sql,
            ).upper(),
        )

        if not match:
            return

        limit = int(
            match.group(1),
        )

        if limit <= 0:
            raise QueryValidationError(
                "LIMIT must be greater than zero."
            )

        if limit > max_limit:
            raise QueryValidationError(
                f"LIMIT cannot exceed {max_limit}."
            )

    # ==========================================================
    # SQL Sanitization Helpers
    # ==========================================================

    @staticmethod
    def _strip_literals_and_comments(
        sql: str,
    ) -> str:
        """
        Remove quoted literals/comments before keyword inspection.

        This prevents text such as 'DROP TABLE' inside a legitimate
        string value from being treated as an SQL operation.
        """

        result: list[str] = []
        i = 0
        length = len(sql)

        while i < length:
            char = sql[i]

            # Single-quoted string.
            if char == "'":
                result.append(" ")
                i += 1

                while i < length:
                    if sql[i] == "'":
                        if (
                            i + 1 < length
                            and sql[i + 1] == "'"
                        ):
                            i += 2
                            continue

                        i += 1
                        break

                    # Backslash escaping is supported by some dialects.
                    if (
                        sql[i] == "\\"
                        and i + 1 < length
                    ):
                        i += 2
                    else:
                        i += 1

                continue

            # Double-quoted identifier.
            if char == '"':
                result.append(" ")
                i += 1

                while i < length:
                    if sql[i] == '"':
                        if (
                            i + 1 < length
                            and sql[i + 1] == '"'
                        ):
                            i += 2
                            continue

                        i += 1
                        break

                    i += 1

                continue

            # Line comment.
            if (
                char == "-"
                and i + 1 < length
                and sql[i + 1] == "-"
            ):
                result.append(" ")
                i += 2

                while i < length and sql[i] not in "\r\n":
                    i += 1

                continue

            # Block comment.
            if (
                char == "/"
                and i + 1 < length
                and sql[i + 1] == "*"
            ):
                result.append(" ")
                i += 2

                while i + 1 < length:
                    if (
                        sql[i] == "*"
                        and sql[i + 1] == "/"
                    ):
                        i += 2
                        break

                    i += 1

                continue

            result.append(char)
            i += 1

        return "".join(result)


query_validator = QueryValidator()