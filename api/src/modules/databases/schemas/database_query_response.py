from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class DatabaseQueryResponse(BaseModel):
    """
    Provider-neutral response contract for database capabilities.

    The model deliberately keeps database result data flexible because the
    shape of a query is determined at runtime by the user's request and the
    connected database schema.
    """

    model_config = ConfigDict(
        extra="allow",
    )

    sql: str = ""

    rows: list[dict[str, Any]] = Field(
        default_factory=list,
    )

    total_rows: int = 0

    execution_time: float = 0.0

    columns: list[str] = Field(
        default_factory=list,
    )

    summary: str | None = None

    metrics: list[dict[str, Any]] = Field(
        default_factory=list,
    )

    insights: list[str] = Field(
        default_factory=list,
    )

    visualization: dict[str, Any] | None = None

    suggested_questions: list[str] = Field(
        default_factory=list,
    )

    result: dict[str, Any] = Field(
        default_factory=dict,
    )

    column_profiles: dict[str, dict[str, Any]] = Field(
        default_factory=dict,
    )

    metadata: dict[str, Any] = Field(
        default_factory=dict,
    )