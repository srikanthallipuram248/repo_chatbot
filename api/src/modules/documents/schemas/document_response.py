from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: int

    title: str

    original_file_name: str

    stored_file_name: str

    file_extension: str

    mime_type: str

    file_size: int

    processing_status: str

    total_pages: Optional[int] = None

    total_chunks: int

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )