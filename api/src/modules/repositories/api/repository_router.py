from __future__ import annotations

import logging
from uuid import UUID

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Query,
    Response,
    status,
)
from sqlalchemy.orm import Session

from src.core.database import (
    SessionLocal,
    get_db,
)

from src.modules.repositories.schemas.repository_request import (
    RepositoryRequest,
)
from src.modules.repositories.schemas.repository_response import (
    RepositoryResponse,
)
from src.modules.repositories.schemas.repository_status_response import (
    RepositoryStatusResponse,
)

from src.modules.repositories.services.repository_service import (
    RepositoryService,
)
from src.modules.repositories.services.repository_search_service import (
    RepositorySearchService,
)

from src.modules.repositories.processing.repository_processing_service import (
    RepositoryProcessingService,
)

from src.ai.embeddings.embedding_service import (
    EmbeddingService,
)

from src.ai.vectorstores.qdrant_service import (
    QdrantService,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"],
)


# ==========================================================
# Background Processing
# ==========================================================

def process_repository(
    repository_id: UUID,
) -> None:
    """
    Background repository processing.
    Uses a fresh database session.
    """

    logger.info("=" * 80)
    logger.info("BACKGROUND TASK STARTED")
    logger.info("Repository ID: %s", repository_id)
    logger.info("=" * 80)

    db = SessionLocal()

    try:
        logger.info("Creating RepositoryService...")

        service = RepositoryService(db)

        logger.info("Loading repository from database...")

        repository = service.get_repository(
            repository_id,
        )

        if repository is None:
            logger.error(
                "Repository %s not found.",
                repository_id,
            )
            return

        logger.info(
            "Repository loaded successfully."
        )

        logger.info(
            "Initializing EmbeddingService..."
        )

        embedding_service = EmbeddingService()

        logger.info(
            "EmbeddingService initialized."
        )

        logger.info(
            "Initializing QdrantService..."
        )

        qdrant_service = QdrantService()

        logger.info(
            "QdrantService initialized."
        )

        processing_service = RepositoryProcessingService(
            db=db,
            embedding_service=embedding_service,
            qdrant_service=qdrant_service,
        )

        logger.info(
            "Starting repository processing..."
        )

        processing_service.process(
            repository,
        )

        logger.info(
            "Repository processing completed."
        )

    except Exception:
        logger.exception(
            "Background repository processing failed."
        )
        raise

    finally:
        logger.info(
            "Closing background database session."
        )
        db.close()


# ==========================================================
# Create Repository
# ==========================================================

@router.post(
    "",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create repository",
)
def create_repository(
    request: RepositoryRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> RepositoryResponse:
    """
    Register repository and start background processing.
    """

    service = RepositoryService(db)

    repository = service.create_repository(
        request,
    )

    logger.info(
        "Repository created: %s",
        repository.id,
    )

    if repository.status != "completed":

        logger.info(
            "Scheduling background processing..."
        )

        background_tasks.add_task(
            process_repository,
            repository.id,
        )

    else:

        logger.info(
            "Repository already completed."
        )

    return repository


# ==========================================================
# List Repositories
# ==========================================================

@router.get(
    "",
    response_model=list[RepositoryResponse],
    summary="List repositories",
)
def list_repositories(
    db: Session = Depends(get_db),
) -> list[RepositoryResponse]:

    service = RepositoryService(db)

    return service.list_repositories()


# ==========================================================
# Get Repository
# ==========================================================

@router.get(
    "/{repository_id}",
    response_model=RepositoryResponse,
    summary="Get repository",
)
def get_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
) -> RepositoryResponse:

    service = RepositoryService(db)

    repository = service.get_repository(
        repository_id,
    )

    if repository is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found",
        )

    return repository


# ==========================================================
# Repository Status
# ==========================================================

@router.get(
    "/{repository_id}/status",
    response_model=RepositoryStatusResponse,
    summary="Get repository status",
)
def get_repository_status(
    repository_id: UUID,
    db: Session = Depends(get_db),
) -> RepositoryStatusResponse:

    service = RepositoryService(db)

    repository = service.get_repository_status(
        repository_id,
    )

    if repository is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found",
        )

    return repository


# ==========================================================
# Repository Search
# ==========================================================

@router.get(
    "/{repository_id}/search",
    summary="Semantic repository search",
)
def search_repository(
    repository_id: UUID,
    query: str = Query(
        ...,
        min_length=2,
    ),
    top_k: int = Query(
        10,
        ge=1,
        le=50,
    ),
):

    service = RepositorySearchService()

    return service.search(
        repository_id=repository_id,
        query=query,
        top_k=top_k,
    )


# ==========================================================
# Delete Repository
# ==========================================================

@router.delete(
    "/{repository_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
) -> Response:

    service = RepositoryService(db)

    service.delete_repository(
        repository_id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )