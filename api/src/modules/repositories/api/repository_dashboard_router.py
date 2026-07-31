from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.common.responses import ApiResponse
from src.core.database import get_db
from src.modules.repositories.services.repository_dashboard_service import (
    RepositoryDashboardService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Dashboard"],
)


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