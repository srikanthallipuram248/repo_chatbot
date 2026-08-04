from __future__ import annotations

from threading import Lock
from uuid import UUID

from sqlalchemy.orm import Session

from src.modules.databases.connectors.base_connector import BaseConnector
from src.modules.databases.connectors.postgres_connector import (
    PostgresConnector,
)
from src.modules.databases.models.database_connection_model import (
    DatabaseConnection,
)
from src.modules.databases.repositories.database_connection_repository import (
    DatabaseConnectionRepository,
)


class ConnectionService:
    """
    Runtime connection manager.

    Responsible for:

    - Active connector cache
    - Creating connectors
    - Loading saved connections
    - Connection testing
    """

    def __init__(self) -> None:

        self._connections: dict[str, BaseConnector] = {}

        self._lock = Lock()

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

        with self._lock:

            if connection_id in self._connections:
                return self._connections[connection_id]

            connector = self._build_connector(
                database_type=database_type,
                host=host,
                port=port,
                database=database,
                username=username,
                password=password,
            )

            connector.connect()

            self._connections[connection_id] = connector

            return connector

    # =====================================================
    # Load Saved Connection
    # =====================================================

    def load_connection(
        self,
        db: Session,
        connection_id: UUID,
    ) -> BaseConnector:

        key = str(connection_id)

        if key in self._connections:
            return self._connections[key]

        repository = DatabaseConnectionRepository(db)

        connection = repository.get_by_id(connection_id)

        if connection is None:
            raise ValueError(
                "Database connection not found."
            )

        connector = self._build_connector_from_model(
            connection,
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

        connector = self._connections.get(connection_id)

        if connector is None:
            raise ValueError(
                f"Connection '{connection_id}' not found."
            )

        return connector

    # =====================================================
    # Remove Connection
    # =====================================================

    def remove_connection(
        self,
        connection_id: str,
    ) -> None:

        with self._lock:

            connector = self._connections.pop(
                connection_id,
                None,
            )

            if connector:
                connector.disconnect()

    # =====================================================
    # Test Connection
    # =====================================================

    def test_connection(
        self,
        connection_id: str,
    ) -> bool:

        connector = self.get_connection(connection_id)

        return connector.test_connection()

    # =====================================================
    # List Active Connections
    # =====================================================

    def list_connections(
        self,
    ) -> list[str]:

        return list(self._connections.keys())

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

        database_type = database_type.lower()

        if database_type == "postgresql":
            return PostgresConnector(
                host=host,
                port=port,
                database=database,
                username=username,
                password=password,
            )

        # Future connectors

        # elif database_type == "mysql":
        #     return MySQLConnector(...)

        # elif database_type == "sqlserver":
        #     return SQLServerConnector(...)

        # elif database_type == "oracle":
        #     return OracleConnector(...)

        # elif database_type == "sqlite":
        #     return SQLiteConnector(...)

        # elif database_type == "mongodb":
        #     return MongoDBConnector(...)

        raise NotImplementedError(
            f"{database_type} connector is not implemented."
        )

    # =====================================================
    # Build Connector From Model
    # =====================================================

    def _build_connector_from_model(
        self,
        connection: DatabaseConnection,
    ) -> BaseConnector:

        return self._build_connector(
            database_type=connection.database_type.value,
            host=connection.host,
            port=connection.port,
            database=connection.database_name,
            username=connection.username,
            password=connection.password,
        )


connection_service = ConnectionService()