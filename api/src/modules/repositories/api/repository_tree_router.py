from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db

from src.modules.repositories.schemas.repository_tree_response import (
    RepositoryTreeResponse,
)

from src.modules.repositories.services.repository_tree_service import (
    RepositoryTreeService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Tree"],
)


@router.get(
    "/{repository_id}/tree",
    response_model=RepositoryTreeResponse,
)
def get_repository_tree(
    repository_id: UUID,
    db: Session = Depends(get_db),
):

    service = RepositoryTreeService(
        db,
    )

    return service.build_tree(
        repository_id,
    )