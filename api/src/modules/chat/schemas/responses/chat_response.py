from uuid import UUID

from pydantic import BaseModel, Field

from src.modules.chat.schemas.responses.response_types import (
    ResponseType,
    SectionType,
)


class SourceResponse(BaseModel):

    type: str = "document"

    document_id: int | None = None

    repository_id: str | None = None

    chunk_id: str | None = None

    filename: str | None = None

    page_number: int | None = None

    title: str | None = None

    score: float | None = None

    url: str | None = None


class ResponseSection(BaseModel):
    """
    Represents one UI section in the response.
    """

    title: str

    type: SectionType

    content: str | None = None

    items: list[str] = Field(default_factory=list)

    table: list[dict] = Field(default_factory=list)


class ResponseContent(BaseModel):
    """
    Structured AI response.
    """

    title: str

    overview: str | None = None

    sections: list[ResponseSection] = Field(default_factory=list)

    key_takeaways: list[str] = Field(default_factory=list)


class ChatResponse(BaseModel):
    """
    Complete chat response returned to the frontend.
    """

    # Legacy plain-text response
    answer: str | None = None

    # New structured response
    content: ResponseContent | None = None

    sources: list[SourceResponse] = Field(default_factory=list)

    documents_found: bool = False

    response_type: ResponseType = ResponseType.DOCUMENT

    actions: list[str] = Field(default_factory=list)