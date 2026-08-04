from __future__ import annotations

from pydantic import BaseModel


class DatabaseQueryRequest(BaseModel):
    """
    Natural language database query.
    """

    connection_id: str

    question: str

    include_schema: bool = True

    max_rows: int = 100