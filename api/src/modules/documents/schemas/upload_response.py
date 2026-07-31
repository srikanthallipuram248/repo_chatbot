from pydantic import BaseModel


class UploadResponse(BaseModel):
    id: int

    message: str

    processing_status: str