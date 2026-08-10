from __future__ import annotations

from threading import Lock
from uuid import UUID

from sqlalchemy.orm import Session

from src.modules.databases.connectors.base_connector import BaseConnector
from src.modules.databases.connectors.postgres_connector import PostgresConnector
from src.modules.databases.models.database_connection_model import DatabaseConnection
from src.modules.databases.repositories.database_connection_repository import (
    DatabaseConnectionRepository,
)


class ConnectionService:
    """
    Runtime database connection manager.

    The service owns connector lifecycle and caching. Database-specific
    behavior is delegated to connector implementations.

    A new database type is registered through `_connector_factories`;
    the rest of the service remains unchanged.
    """

    def __init__(self) -> None:
        self._connections: dict[str, BaseConnector] = {}
        self._lock = Lock()

        self._connector_factories = {
            "postgresql": self._build_postgresql,
        }

    # =====================================================
    # Create Runtime Connection
    # =====================================================

    def create_connection(
        self,
        connection_id: str,
        database_type: str,
        host: str,
        port: int,
        database: str,
        username: str,
        password: str,
    ) -> BaseConnector:
        key = self._normalize_id(connection_id)

        with self._lock:
            existing = self._connections.get(key)

            if existing is not None:
                return existing

            connector = self._build_connector(
                database_type=database_type,
                host=host,
                port=port,
                database=database,
                username=username,
                password=password,
            )

            connector.connect()
            self._connections[key] = connector

            return connector

    # =====================================================
    # Load Saved Connection
    # =====================================================

    def load_connection(
        self,
        db: Session,
        connection_id: UUID | str,
    ) -> BaseConnector:
        key = self._normalize_id(connection_id)

        with self._lock:
            existing = self._connections.get(key)

            if existing is not None:
                return existing

            repository = DatabaseConnectionRepository(db)

            connection = repository.get_by_id(
                self._normalize_uuid(connection_id)
            )

            if connection is None:
                raise ValueError(
                    "Database connection not found."
                )

            connector = self._build_connector_from_model(
                connection
            )

            connector.connect()
            self._connections[key] = connector

            return connector

    # =====================================================
    # Get Runtime Connection
    # =====================================================

    def get_connection(
        self,
        connection_id: str,
    ) -> BaseConnector:
        key = self._normalize_id(connection_id)

        connector = self._connections.get(key)

        if connector is None:
            raise ValueError(
                f"Connection '{key}' not found."
            )

        return connector

    # =====================================================
    # Remove Connection
    # =====================================================

    def remove_connection(
        self,
        connection_id: str,
    ) -> None:
        key = self._normalize_id(connection_id)

        with self._lock:
            connector = self._connections.pop(
                key,
                None,
            )

            if connector is not None:
                connector.disconnect()

    # =====================================================
    # Test Connection
    # =====================================================

    def test_connection(
        self,
        connection_id: str,
    ) -> bool:
        connector = self.get_connection(
            connection_id
        )

        return connector.test_connection()

    # =====================================================
    # List Active Connections
    # =====================================================

    def list_connections(self) -> list[str]:
        with self._lock:
            return list(
                self._connections.keys()
            )

    # =====================================================
    # Build Connector
    # =====================================================

    def _build_connector(
        self,
        database_type: str,
        host: str,
        port: int,
        database: str,
        username: str,
        password: str,
    ) -> BaseConnector:
        kind = (
            str(database_type or "")
            .strip()
            .lower()
        )

        if not kind:
            raise ValueError(
                "database_type is required."
            )

        factory = self._connector_factories.get(
            kind
        )

        if factory is None:
            raise NotImplementedError(
                f"Database connector '{kind}' is not registered."
            )

        return factory(
            host=host,
            port=port,
            database=database,
            username=username,
            password=password,
        )

    # =====================================================
    # Model Adapter
    # =====================================================

    def _build_connector_from_model(
        self,
        connection: DatabaseConnection,
    ) -> BaseConnector:
        database_type = connection.database_type.value

        return self._build_connector(
            database_type=database_type,
            host=connection.host,
            port=connection.port,
            database=connection.database_name,
            username=connection.username,
            password=connection.password,
        )

    # =====================================================
    # Connector Factories
    # =====================================================

    @staticmethod
    def _build_postgresql(
        *,
        host: str,
        port: int,
        database: str,
        username: str,
        password: str,
    ) -> BaseConnector:
        return PostgresConnector(
            host=host,
            port=port,
            database=database,
            username=username,
            password=password,
        )

    # =====================================================
    # Helpers
    # =====================================================

    @staticmethod
    def _normalize_id(
        connection_id: UUID | str,
    ) -> str:
        value = str(
            connection_id
        ).strip()

        if not value:
            raise ValueError(
                "connection_id is required."
            )

        return value

    @staticmethod
    def _normalize_uuid(
        connection_id: UUID | str,
    ) -> UUID:
        if isinstance(
            connection_id,
            UUID,
        ):
            return connection_id

        try:
            return UUID(
                str(connection_id)
            )
        except (
            TypeError,
            ValueError,
        ) as exc:
            raise ValueError(
                "connection_id must be a valid UUID."
            ) from exc


connection_service = ConnectionService()