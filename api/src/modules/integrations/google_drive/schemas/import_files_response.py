from pydantic import BaseModel


class ImportedDocument(BaseModel):
    id: int
    title: str
    processing_status: str


class ImportFilesResponse(BaseModel):
    message: str

    documents: list[ImportedDocument]