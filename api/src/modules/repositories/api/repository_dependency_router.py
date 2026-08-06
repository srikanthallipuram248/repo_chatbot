from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db

from src.modules.repositories.schemas.repository_dependency_response import (
    RepositoryDependencyGraphResponse,
)

from src.modules.repositories.services.repository_dependency_service import (
    RepositoryDependencyService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Dependency Graph"],
)


@router.get(
    "/{repository_id}/dependencies",
    response_model=RepositoryDependencyGraphResponse,
)
def get_repository_dependencies(
    repository_id: UUID,
    db: Session = Depends(get_db),
):

    service = RepositoryDependencyService(
        db,
    )

    return service.analyze(
        repository_id,
    )