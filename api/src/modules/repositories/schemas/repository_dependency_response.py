from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class DependencyNode(BaseModel):

    id: str

    name: str

    type: str


class DependencyEdge(BaseModel):

    source: str

    target: str

    type: str

    line: int | None = None


class DependencyStatistics(BaseModel):

    nodes: int

    edges: int


class RepositoryDependencyGraphResponse(BaseModel):

    repository_id: UUID

    nodes: list[DependencyNode] = Field(
        default_factory=list,
    )

    edges: list[DependencyEdge] = Field(
        default_factory=list,
    )

    statistics: DependencyStatistics