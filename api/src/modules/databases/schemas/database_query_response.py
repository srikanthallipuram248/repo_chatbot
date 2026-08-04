from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class DatabaseQueryResponse(BaseModel):
    """
    Database query response.
    """

    sql: str

    rows: list[dict[str, Any]]

    total_rows: int

    execution_time: float

    summary: str | None = None

    metrics: list[dict[str, Any]] = []

    insights: list[str] = []

    visualization: dict[str, Any] | None = None

    suggested_questions: list[str] = []