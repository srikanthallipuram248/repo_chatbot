from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


class DatabaseConnectionResponse(BaseModel):
    """
    Database connection response.
    """

    id: UUID

    connection_name: str

    database_type: Literal[
        "postgresql",
        "mysql",
        "sqlserver",
        "oracle",
        "sqlite",
        "mongodb",
    ]

    host: str

    port: int

    database_name: str

    schema_name: str | None = None

    is_default: bool

    status: Literal[
        "active",
        "failed",
        "disconnected",
    ]

    connected: bool

    message: str

    last_connected_at: datetime | None = None

    created_at: datetime

    updated_at: datetime

    class Config:
        from_attributes = True