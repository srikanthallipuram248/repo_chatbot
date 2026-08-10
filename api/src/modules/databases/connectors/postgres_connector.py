from __future__ import annotations

from typing import Any

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError


from src.modules.databases.connectors.base_connector import (
    BaseConnector
)


class PostgresConnector(BaseConnector):
    """
    PostgreSQL database connector.
    """

    def __init__(
        self,
        host: str,
        port: int,
        database: str,
        username: str,
        password: str,
    ) -> None:
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.password = password

        self.engine: Engine | None = None

    @property
    def dialect(self) -> str:
        return "postgresql"

    @property
    def connection_url(self) -> str:
        return (
            f"postgresql+psycopg2://"
            f"{self.username}:{self.password}"
            f"@{self.host}:{self.port}"
            f"/{self.database}"
        )

    def connect(self) -> None:
        if self.engine:
            return

        self.engine = create_engine(
            self.connection_url,
            pool_pre_ping=True,
            pool_recycle=3600,
            future=True,
        )

    def disconnect(self) -> None:
        if self.engine:
            self.engine.dispose()
            self.engine = None

    def is_connected(self) -> bool:
        if self.engine is None:
            return False

        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))

            return True

        except Exception:
            return False

    def test_connection(self) -> bool:
        return self.is_connected()

    def execute(
        self,
        query: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        self._ensure_connection()

        with self.engine.begin() as conn:
            result = conn.execute(
                text(query),
                params or {},
            )

        return result.rowcount

    def fetch_all(
        self,
        query: str,
        params: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        self._ensure_connection()

        with self.engine.connect() as conn:
            result = conn.execute(
                text(query),
                params or {},
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    def fetch_one(
        self,
        query: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        self._ensure_connection()

        with self.engine.connect() as conn:
            result = conn.execute(
                text(query),
                params or {},
            )

            row = result.first()

            if row is None:
                return None

            return dict(row._mapping)

    def get_tables(self) -> list[str]:
        self._ensure_connection()

        inspector = inspect(self.engine)

        return inspector.get_table_names()

    def get_table_schema(
        self,
        table_name: str,
    ) -> list[dict[str, Any]]:
        self._ensure_connection()

        inspector = inspect(self.engine)

        columns = inspector.get_columns(table_name)

        schema: list[dict[str, Any]] = []

        for column in columns:
            schema.append(
                {
                    "name": column["name"],
                    "type": str(column["type"]),
                    "nullable": column["nullable"],
                    "default": column.get("default"),
                }
            )

        return schema

    def _ensure_connection(self) -> None:
        if self.engine is None:
            self.connect()

        if self.engine is None:
            raise SQLAlchemyError(
                "Unable to establish database connection."
            )