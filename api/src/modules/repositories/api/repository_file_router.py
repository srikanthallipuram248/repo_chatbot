from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db

from src.modules.repositories.schemas.repository_file_response import (
    RepositoryFileResponse,
)

from src.modules.repositories.services.repository_file_service import (
    RepositoryFileService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Files"],
)


@router.get(
    "/{repository_id}/file",
    response_model=RepositoryFileResponse,
)
def get_repository_file(
    repository_id: UUID,
    path: str,
    db: Session = Depends(get_db),
):

    service = RepositoryFileService(
        db,
    )

    return service.get_file(
        repository_id,
        path,
    )