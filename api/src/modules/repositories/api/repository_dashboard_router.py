from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.common.responses import ApiResponse
from src.core.database import get_db

from src.modules.repositories.services.repository_dashboard_service import (
    RepositoryDashboardService,
)
from src.modules.repositories.services.repository_tree_service import (
    RepositoryTreeService,
)
from src.modules.repositories.services.repository_file_service import (
    RepositoryFileService,
)
from src.modules.repositories.services.repository_navigation_service import (
    RepositoryNavigationService,
)
from src.modules.repositories.services.repository_architecture_service import (
    RepositoryArchitectureService,
)
from src.modules.repositories.services.repository_dependency_service import (
    RepositoryDependencyService,
)
from src.modules.repositories.services.repository_symbol_service import (
    RepositorySymbolService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Dashboard"],
)


# ==========================================================
# Dashboard
# ==========================================================


@router.get("/{repository_id}/dashboard")
def get_repository_dashboard(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get repository dashboard.
    """

    service = RepositoryDashboardService(db)

    dashboard = service.get_dashboard(
        repository_id=repository_id,
    )

    return ApiResponse(
        data=dashboard,
        message="Repository dashboard retrieved successfully.",
    )


# ==========================================================
# Repository Tree
# ==========================================================


@router.get("/{repository_id}/tree")
def get_repository_tree(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get repository tree.
    """

    service = RepositoryTreeService(db)

    tree = service.build_tree(
        repository_id,
    )

    return ApiResponse(
        data=tree,
        message="Repository tree retrieved successfully.",
    )


# ==========================================================
# Repository File
# ==========================================================


@router.get("/{repository_id}/file")
def get_repository_file(
    repository_id: UUID,
    path: str,
    db: Session = Depends(get_db),
):
    """
    Get repository file content.
    """

    service = RepositoryFileService(db)

    file = service.get_file(
        repository_id,
        path,
    )

    return ApiResponse(
        data=file,
        message="Repository file retrieved successfully.",
    )


# ==========================================================
# Repository Architecture
# ==========================================================


@router.get("/{repository_id}/architecture")
def get_repository_architecture(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get repository architecture.
    """

    service = RepositoryArchitectureService(db)

    architecture = service.analyze(
        repository_id,
    )

    return ApiResponse(
        data=architecture,
        message="Repository architecture retrieved successfully.",
    )


# ==========================================================
# Repository Dependencies
# ==========================================================


@router.get("/{repository_id}/dependencies")
def get_repository_dependencies(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get repository dependencies.
    """

    service = RepositoryDependencyService(db)

    dependencies = service.analyze(
        repository_id,
    )

    return ApiResponse(
        data=dependencies,
        message="Repository dependencies retrieved successfully.",
    )


# ==========================================================
# Repository Symbols
# ==========================================================


@router.get("/{repository_id}/symbols")
def get_repository_symbols(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get repository symbols.
    """

    service = RepositorySymbolService(db)

    symbols = service.analyze(
        repository_id,
    )

    return ApiResponse(
        data=symbols,
        message="Repository symbols retrieved successfully.",
    )


# ==========================================================
# Repository Search
# ==========================================================


@router.get("/{repository_id}/search")
def search_repository(
    repository_id: UUID,
    query: str,
    db: Session = Depends(get_db),
):
    """
    Search repository files and folders.
    """

    service = RepositoryNavigationService(db)

    results = service.search_files(
        repository_id,
        query,
    )

    return ApiResponse(
        data=results,
        message="Repository search completed successfully.",
    )