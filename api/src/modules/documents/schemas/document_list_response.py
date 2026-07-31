from typing import List

from pydantic import BaseModel

from .document_response import DocumentResponse


class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]

    total: int