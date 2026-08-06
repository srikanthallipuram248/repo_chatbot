from __future__ import annotations

from pydantic import BaseModel


class RepositorySearchItem(BaseModel):

    file_path: str

    title: str

    chunk_type: str

    language: str

    score: float

    text: str


class RepositorySearchResponse(BaseModel):

    query: str

    total_results: int

    results: list[RepositorySearchItem]