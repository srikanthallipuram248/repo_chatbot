from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from src.core.database import get_db

from src.modules.repositories.schemas.repository_symbol_response import (
    RepositorySymbolResponse,
)

from src.modules.repositories.services.repository_symbol_service import (
    RepositorySymbolService,
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Symbols"],
)


@router.get(
    "/{repository_id}/symbols",
    response_model=RepositorySymbolResponse,
)
def get_repository_symbols(
    repository_id: UUID,
    db: Session = Depends(get_db),
):

    service = RepositorySymbolService(
        db,
    )

    return service.analyze(
        repository_id,
    )