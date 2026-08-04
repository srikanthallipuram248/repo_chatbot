from __future__ import annotations

from pydantic import BaseModel
from pydantic import Field


class DatabaseConnectionRequest(BaseModel):
    """
    Create Database Connection Request.
    """

    connection_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
    )

    database_type: str = Field(
        ...,
        description="postgresql | mysql | sqlserver | oracle | sqlite | mongodb",
    )

    host: str = Field(
        ...,
        min_length=1,
    )

    port: int = Field(
        ...,
        gt=0,
        lt=65536,
    )

    database_name: str = Field(
        ...,
        min_length=1,
    )

    username: str = Field(
        ...,
        min_length=1,
    )

    password: str = Field(
        ...,
        min_length=1,
    )

    schema_name: str | None = None

    is_default: bool = False