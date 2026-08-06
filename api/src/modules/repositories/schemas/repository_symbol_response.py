from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel


class RepositorySymbol(BaseModel):

    type: str

    name: str

    signature: str

    path: str

    line: int


class RepositorySymbolResponse(BaseModel):

    repository_id: UUID

    total_symbols: int

    symbols: list[RepositorySymbol]