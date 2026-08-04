from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from src.core.database import Base


class DatabaseType(str, enum.Enum):
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLSERVER = "sqlserver"
    ORACLE = "oracle"
    SQLITE = "sqlite"
    MONGODB = "mongodb"


class DatabaseConnectionStatus(str, enum.Enum):
    ACTIVE = "active"
    FAILED = "failed"
    DISCONNECTED = "disconnected"


class DatabaseConnection(Base):
    """
    Stores user database connections.

    One user can have multiple connections.

    Example:

    User
      ├── Local PostgreSQL
      ├── Production PostgreSQL
      ├── MySQL Dev
      ├── SQL Server
      └── MongoDB
    """

    __tablename__ = "database_connections"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
    )

    connection_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    database_type: Mapped[DatabaseType] = mapped_column(
        Enum(DatabaseType),
        nullable=False,
    )

    host: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    port: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    database_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    username: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    password: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    schema_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    connection_uri: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    is_default: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    status: Mapped[DatabaseConnectionStatus] = mapped_column(
        Enum(DatabaseConnectionStatus),
        default=DatabaseConnectionStatus.DISCONNECTED,
        nullable=False,
    )

    last_connected_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<DatabaseConnection("
            f"id={self.id}, "
            f"name='{self.connection_name}', "
            f"type='{self.database_type.value}')>"
        )