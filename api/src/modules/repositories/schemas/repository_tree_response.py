from __future__ import annotations

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class RepositoryTreeNode(BaseModel):

    name: str

    path: str

    type: Literal[
        "directory",
        "file",
    ]

    children: list["RepositoryTreeNode"] = Field(
        default_factory=list,
    )


class RepositoryTreeResponse(BaseModel):

    repository_id: UUID

    tree: list[RepositoryTreeNode]


RepositoryTreeNode.model_rebuild()