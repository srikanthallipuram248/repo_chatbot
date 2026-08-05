from __future__ import annotations

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session


from src.core.database import get_db
from src.modules.authentication.dependencies import (
    get_current_user,
)
from src.modules.documents.schemas.document_list_response import (
    DocumentListResponse,
)
from src.modules.documents.schemas.document_response import (
    DocumentResponse,
)
from src.modules.documents.schemas.upload_response import (
    UploadResponse,
)
from src.modules.documents.services.document_service import (
    DocumentService,
)
from src.modules.users.models.user_model import User

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


# ==========================================================
# Dependency
# ==========================================================

def get_document_service(
    db: Session = Depends(get_db),
) -> DocumentService:
    return DocumentService(db)


# ==========================================================
# Upload Document
# ==========================================================

@router.post(
    "/upload",
    response_model=UploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a document",
)
async def upload_document(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
):

    return await service.upload_document(
        title=title,
        file=file,
        uploaded_by=current_user.id,
        background_tasks=background_tasks,
    )


# ==========================================================
# List Documents
# ==========================================================

@router.get(
    "",
    response_model=DocumentListResponse,
    summary="List documents",
)
async def list_documents(
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
):

    documents = await service.list_documents()

    return DocumentListResponse(
        documents=documents,
        total=len(documents),
    )


# ==========================================================
# Get Document
# ==========================================================

@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
    summary="Get document",
)
async def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
):

    return await service.get_document(
        document_id=document_id,
    )


# ==========================================================
# Document Preview
# ==========================================================

@router.get(
    "/{document_id}/preview",
    summary="Preview document",
)
async def preview_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
):
    return await service.preview_document(
        document_id=document_id,
    )


# ==========================================================
# Chunk Preview
# ==========================================================

@router.get(
    "/chunks/{chunk_id}",
    summary="Preview original document chunk",
)
async def preview_chunk(
    chunk_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
):
    return await service.preview_chunk(
        chunk_id=chunk_id,
    )

# ==========================================================
# Processing Status
# ==========================================================

@router.get(
    "/{document_id}/status",
    summary="Get document processing status",
)
async def get_document_status(
    document_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
):

    document = await service.get_document(
        document_id=document_id,
    )

    return {
        "document_id": document.id,
        "status": document.processing_status,
    }


# ==========================================================
# Delete Document
# ==========================================================

@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete document",
)
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
):

    await service.delete_document(
        document_id=document_id,
    )