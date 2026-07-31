from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class CreateDocumentRequest(BaseModel):
    """
    Metadata provided along with the uploaded document.
    The actual file is received separately using UploadFile.
    """

    title: str = Field(
        min_length=1,
        max_length=255,
        description="Display title of the document"
    )


class UpdateDocumentRequest(BaseModel):
    """
    Update document metadata.
    """

    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    model_config = ConfigDict(
        extra="forbid"
    )