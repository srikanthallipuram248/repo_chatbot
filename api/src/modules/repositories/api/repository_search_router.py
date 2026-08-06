from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db

from src.modules.repositories.services.repository_search_service import (
    RepositorySearchService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Search"],
)


@router.get(
    "/{repository_id}/search",
)
def search_repository(
    repository_id: UUID,
    query: str,
    top_k: int = 10,
    db: Session = Depends(get_db),
):

    service = RepositorySearchService()

    return service.search(
        repository_id=repository_id,
        query=query,
        top_k=top_k,
    )