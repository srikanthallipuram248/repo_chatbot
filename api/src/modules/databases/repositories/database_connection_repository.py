from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from src.modules.databases.models.database_connection_model import (
    DatabaseConnection,
)


class DatabaseConnectionRepository:
    """
    Handles CRUD operations for database connections.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

    # =====================================================
    # Create
    # =====================================================

    def create(
        self,
        connection: DatabaseConnection,
    ) -> DatabaseConnection:

        self.db.add(connection)

        self.db.commit()

        self.db.refresh(connection)

        return connection

    # =====================================================
    # Get by ID
    # =====================================================

    def get_by_id(
        self,
        connection_id: UUID,
    ) -> DatabaseConnection | None:

        return (
            self.db.query(DatabaseConnection)
            .filter(
                DatabaseConnection.id == connection_id,
            )
            .first()
        )

    # =====================================================
    # Get by Name
    # =====================================================

    def get_by_name(
        self,
        *,
        user_id: int,
        connection_name: str,
    ) -> DatabaseConnection | None:

        return (
            self.db.query(DatabaseConnection)
            .filter(
                DatabaseConnection.user_id == user_id,
                DatabaseConnection.connection_name == connection_name,
            )
            .first()
        )

    # =====================================================
    # Get Default Connection
    # =====================================================

    def get_default(
        self,
        user_id: int,
    ) -> DatabaseConnection | None:

        return (
            self.db.query(DatabaseConnection)
            .filter(
                DatabaseConnection.user_id == user_id,
                DatabaseConnection.is_default.is_(True),
            )
            .first()
        )

    # =====================================================
    # List Connections
    # =====================================================

    def list_connections(
        self,
        user_id: int,
    ) -> list[DatabaseConnection]:

        return (
            self.db.query(DatabaseConnection)
            .filter(
                DatabaseConnection.user_id == user_id,
            )
            .order_by(
                DatabaseConnection.connection_name.asc(),
            )
            .all()
        )

    # =====================================================
    # Update
    # =====================================================

    def update(
        self,
        connection: DatabaseConnection,
    ) -> DatabaseConnection:

        self.db.commit()

        self.db.refresh(connection)

        return connection

    # =====================================================
    # Delete
    # =====================================================

    def delete(
        self,
        connection: DatabaseConnection,
    ) -> None:

        self.db.delete(connection)

        self.db.commit()

    # =====================================================
    # Clear Default Connection
    # =====================================================

    def clear_default(
        self,
        user_id: int,
    ) -> None:

        (
            self.db.query(DatabaseConnection)
            .filter(
                DatabaseConnection.user_id == user_id,
                DatabaseConnection.is_default.is_(True),
            )
            .update(
                {
                    DatabaseConnection.is_default: False,
                }
            )
        )

        self.db.commit()