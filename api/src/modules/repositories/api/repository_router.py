from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.modules.repositories.schemas.repository_request import (
    RepositoryRequest,
)
from src.modules.repositories.schemas.repository_response import (
    RepositoryResponse,
)
from src.modules.repositories.services.repository_search_service import (
    RepositorySearchService,
)
from src.modules.repositories.services.repository_service import (
    RepositoryService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"],
)


@router.post(
    "",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create repository",
)
def create_repository(
    request: RepositoryRequest,
    db: Session = Depends(get_db),
) -> RepositoryResponse:
    """
    Register and analyze a repository.
    """

    service = RepositoryService(db)

    return service.create_repository(request)


@router.get(
    "",
    response_model=list[RepositoryResponse],
    summary="List repositories",
)
def list_repositories(
    db: Session = Depends(get_db),
) -> list[RepositoryResponse]:
    """
    Return all registered repositories.
    """

    service = RepositoryService(db)

    return service.list_repositories()


@router.get(
    "/{repository_id}",
    response_model=RepositoryResponse,
    summary="Get repository",
)
def get_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
) -> RepositoryResponse:
    """
    Return a repository by its identifier.
    """

    service = RepositoryService(db)

    return service.get_repository(repository_id)


@router.get(
    "/{repository_id}/search",
    summary="Semantic repository search",
)
def search_repository(
    repository_id: UUID,
    query: str = Query(
        ...,
        min_length=2,
        description="Search query",
    ),
    top_k: int = Query(
        10,
        ge=1,
        le=50,
        description="Maximum number of results",
    ),
):
    """
    Perform semantic search within a repository.
    """

    service = RepositorySearchService()

    return service.search(
        repository_id=repository_id,
        query=query,
        top_k=top_k,
    )


@router.delete(
    "/{repository_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete repository",
)
def delete_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
) -> Response:
    """
    Delete a repository and all associated data.
    """

    service = RepositoryService(db)

    service.delete_repository(repository_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )
