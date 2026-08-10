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

from src.modules.repositories.services.repository_navigation_service import (
    RepositoryNavigationService,
)

from src.modules.repositories.services.repository_tree_service import (
    RepositoryTreeService,
)

from src.modules.repositories.services.repository_file_service import (
    RepositoryFileService,
)

from src.modules.repositories.services.repository_symbol_service import (
    RepositorySymbolService,
)

from src.modules.repositories.services.repository_architecture_service import (
    RepositoryArchitectureService,
)

from src.modules.repositories.services.repository_dependency_service import (
    RepositoryDependencyService,
)

from src.modules.repositories.services.repository_dashboard_service import (
    RepositoryDashboardService,
)

from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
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

    Creates a fresh database session and runs the complete
    repository processing pipeline.

    Any initialization or processing failure is persisted as
    FAILED so the repository cannot remain stuck in PENDING,
    CLONING, or another processing state indefinitely.
    """

    print("\n========== PROCESS REPOSITORY ==========")
    print("Repository ID :", repository_id)
    print("Function Entered Successfully")
    print("========================================\n")

    db = SessionLocal()

    try:
        # --------------------------------------------------
        # Load repository
        # --------------------------------------------------

        logger.info(
            "Creating RepositoryService..."
        )

        service = RepositoryService(
            db,
        )

        logger.info(
            "Loading repository from database..."
        )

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

        # --------------------------------------------------
        # Initialize embedding service
        # --------------------------------------------------

        logger.info(
            "Initializing EmbeddingService..."
        )

        embedding_service = EmbeddingService()

        logger.info(
            "EmbeddingService initialized."
        )

        # --------------------------------------------------
        # Initialize Qdrant
        # --------------------------------------------------

        logger.info(
            "Initializing QdrantService..."
        )

        qdrant_service = QdrantService()

        logger.info(
            "QdrantService initialized."
        )

        # --------------------------------------------------
        # Repository processing
        # --------------------------------------------------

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
            "Repository processing completed | repository=%s",
            repository_id,
        )

    except Exception as exc:
        # --------------------------------------------------
        # ALWAYS mark repository as FAILED
        # --------------------------------------------------

        logger.exception(
            "Background repository processing failed | "
            "repository=%s",
            repository_id,
        )

        try:
            failed_service = RepositoryService(
                db,
            )

            failed_repository = (
                failed_service.get_repository(
                    repository_id,
                )
            )

            if failed_repository is not None:
                failed_service.repository_repository.update_status(
                    repository_id,
                    RepositoryStatus.FAILED,
                )

                logger.error(
                    (
                        "Repository marked FAILED | "
                        "repository=%s | "
                        "error=%s"
                    ),
                    repository_id,
                    str(exc),
                )

        except Exception:
            logger.exception(
                (
                    "Unable to mark repository as FAILED | "
                    "repository=%s"
                ),
                repository_id,
            )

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
        
        print("\n========== CREATE REPOSITORY ==========")
        print("Repository ID :", repository.id)
        print("Repository Status :", repository.status)
        print("Scheduling Background Task...")
        print("=======================================\n")

        logger.warning(
            "========== BEFORE BACKGROUND TASK =========="
        )
        logger.warning(
            "Repository ID: %s",
            repository.id,
        )

        background_tasks.add_task(
            process_repository,
            repository.id,
        )

        logger.warning(
            "========== AFTER BACKGROUND TASK =========="
        )

        logger.info(
            "Background repository processing task scheduled | repository=%s",
            repository.id,
        )

    else:

        logger.info(
            "Repository already completed."
        )

    return repository

# repository get by ID

@router.get(
    "/{repository_id}/dashboard",
    summary="Repository dashboard",
)
def repository_dashboard(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    service = RepositoryDashboardService(db)

    return service.get_dashboard(
        repository_id,
    )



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
    db: Session = Depends(get_db),
):

    service = RepositorySearchService(
        db,
    )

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


@router.get(
    "/{repository_id}/tree",
    summary="Repository tree",
)
def get_repository_tree(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    service = RepositoryTreeService(db)

    return service.build_tree(
        repository_id,
    )
    

@router.get(
    "/{repository_id}/file",
    summary="Repository file",
)
def get_repository_file(
    repository_id: UUID,
    path: str = Query(...),
    db: Session = Depends(get_db),
):
    service = RepositoryFileService(db)

    return service.get_file(
        repository_id,
        path,
    )
    
@router.get(
    "/{repository_id}/directory",
    summary="Repository directory",
)
def list_directory(
    repository_id: UUID,
    path: str = Query(""),
    db: Session = Depends(get_db),
):
    service = RepositoryNavigationService(db)

    return service.list_directory(
        repository_id,
        path,
    )

@router.get(
    "/{repository_id}/files/search",
    summary="Search repository files",
)
def search_repository_files(
    repository_id: UUID,
    query: str = Query(...),
    db: Session = Depends(get_db),
):
    service = RepositoryNavigationService(db)

    return service.search_files(
        repository_id,
        query,
    )

@router.get(
    "/{repository_id}/symbols",
    summary="Repository symbols",
)
def repository_symbols(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    service = RepositorySymbolService(db)

    return service.analyze(
        repository_id,
    )


@router.get(
    "/{repository_id}/architecture",
    summary="Repository architecture",
)
def repository_architecture(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    service = RepositoryArchitectureService(db)

    return service.analyze(
        repository_id,
    )

@router.get(
    "/{repository_id}/dependencies",
    summary="Repository dependencies",
)
def repository_dependencies(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    service = RepositoryDependencyService(db)

    return service.analyze(
        repository_id,
    )