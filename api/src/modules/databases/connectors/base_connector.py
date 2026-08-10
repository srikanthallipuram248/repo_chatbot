from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseConnector(ABC):
    @property
    def dialect(self) -> str:
        return "sql"

    """
    Base interface for all database connectors.

    Supported databases:
        - PostgreSQL
        - MySQL
        - SQL Server
        - Oracle
        - SQLite
        - MongoDB
    """

    @abstractmethod
    def connect(self) -> None:
        """
        Open database connection.
        """
        raise NotImplementedError

    @abstractmethod
    def disconnect(self) -> None:
        """
        Close database connection.
        """
        raise NotImplementedError

    @abstractmethod
    def is_connected(self) -> bool:
        """
        Returns True when connection is active.
        """
        raise NotImplementedError

    @abstractmethod
    def test_connection(self) -> bool:
        """
        Test database connection.
        """
        raise NotImplementedError

    @abstractmethod
    def execute(
        self,
        query: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """
        Execute INSERT/UPDATE/DELETE.
        """
        raise NotImplementedError

    @abstractmethod
    def fetch_all(
        self,
        query: str,
        params: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Execute SELECT and return rows.
        """
        raise NotImplementedError

    @abstractmethod
    def fetch_one(
        self,
        query: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """
        Execute SELECT and return one row.
        """
        raise NotImplementedError

    @abstractmethod
    def get_tables(self) -> list[str]:
        """
        Return database tables.
        """
        raise NotImplementedError

    @abstractmethod
    def get_table_schema(
        self,
        table_name: str,
    ) -> list[dict[str, Any]]:
        """
        Return table schema.
        """
        raise NotImplementedError