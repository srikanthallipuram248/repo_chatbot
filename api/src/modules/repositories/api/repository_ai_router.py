from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.logging import get_logger

from src.modules.repositories.services.repository_ai_service import (
    RepositoryAIService,
)

logger = get_logger(__name__)

router = APIRouter(
    prefix="/repositories",
    tags=["Repository AI"],
)


class RepositoryAIRequest(BaseModel):
    action: str

    file_path: str = ""

    function_name: str | None = None

    class_name: str | None = None

    query: str | None = None

    top_k: int = 10


def get_ai_service(
    db: Session = Depends(get_db),
) -> RepositoryAIService:
    """
    Dependency provider.
    """

    return RepositoryAIService(
        db=db,
    )


@router.post("/{repository_id}/ai")
async def repository_ai(
    repository_id: UUID,
    request: RepositoryAIRequest,
    service: RepositoryAIService = Depends(
        get_ai_service,
    ),
):
    """
    Generic Repository AI endpoint.

    Supported actions

    - explain_file
    - explain_function
    - explain_class
    - review_code
    - generate_docs
    - generate_tests
    - refactor_code
    - search
    """

    logger.info(
        "Repository AI | repository=%s action=%s file=%s",
        repository_id,
        request.action,
        request.file_path,
    )

    action = request.action.lower().strip()

    print("\n========== REPOSITORY AI ==========")
    print("Repository :", repository_id)
    print("Action     :", action)
    print("File       :", request.file_path)
    print("===================================\n")

    if action == "explain_file":

        response = await service.explain_file(
            repository_id=repository_id,
            file_path=request.file_path,
        )

        print("AI Response Length :", len(response))

        return response

    if action == "explain_function":

        if not request.function_name:
            raise HTTPException(
                status_code=400,
                detail="function_name is required.",
            )

        print("Function :", request.function_name)

        return await service.explain_function(
            repository_id=repository_id,
            file_path=request.file_path,
            function_name=request.function_name,
        )

    if action == "explain_class":

        if not request.class_name:
            raise HTTPException(
                status_code=400,
                detail="class_name is required.",
            )

        print("Class :", request.class_name)

        return await service.explain_class(
            repository_id=repository_id,
            file_path=request.file_path,
            class_name=request.class_name,
        )

    if action == "review_code":

        return await service.review_code(
            repository_id=repository_id,
            file_path=request.file_path,
        )

    if action == "generate_docs":

        return await service.generate_documentation(
            repository_id=repository_id,
            file_path=request.file_path,
        )

    if action == "generate_tests":

        return await service.generate_tests(
            repository_id=repository_id,
            file_path=request.file_path,
        )

    if action == "refactor_code":

        return await service.refactor_code(
            repository_id=repository_id,
            file_path=request.file_path,
        )

    if action == "search":

        if not request.query:
            raise HTTPException(
                status_code=400,
                detail="query is required.",
            )

        print("Search Query :", request.query)
        print("Top K        :", request.top_k)

        return service.search(
            repository_id=repository_id,
            query=request.query,
            top_k=request.top_k,
        )

    print("Unsupported Action :", action)

    raise HTTPException(
        status_code=400,
        detail=f"Unsupported action: {request.action}",
    )