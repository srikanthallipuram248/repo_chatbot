from __future__ import annotations

from pydantic import BaseModel, Field


class DatabaseQueryRequest(BaseModel):
    """Generic natural-language database query request."""

    connection_id: str = Field(
        ...,
        min_length=1,
    )

    question: str = Field(
        ...,
        min_length=1,
        max_length=50000,
    )

    max_rows: int = Field(
        default=100,
        ge=1,
        le=1000,
    )
