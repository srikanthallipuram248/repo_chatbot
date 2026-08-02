from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from src.modules.chat.schemas.responses.response_types import (
    ResponseType,
    SectionType,
)


class SourceResponse(BaseModel):
    """
    Supporting source information.
    """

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
    Represents one UI section.
    """

    title: str

    type: SectionType

    content: str | None = None

    items: list[str] = Field(default_factory=list)

    table: list[dict[str, Any]] = Field(default_factory=list)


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
    Complete response returned to frontend.
    """

    # Legacy response
    answer: str | None = None

    # Structured response
    content: ResponseContent | None = None

    # Supporting sources
    sources: list[SourceResponse] = Field(
        default_factory=list
    )

    # Whether enterprise knowledge was found
    documents_found: bool = False

    # Response type
    response_type: ResponseType = (
        ResponseType.DOCUMENT
    )

    # Frontend actions
    actions: list[str] = Field(
        default_factory=list
    )

    # Enterprise metadata
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Additional metadata used by frontend "
            "to determine whether the answer came "
            "from documents, repositories, images, "
            "Google Drive, web search or general AI."
        ),
        examples=[
            {
                "answer_source": "repository",
                "knowledge_type": "repository",
                "documents_found": True,
                "repository_used": True,
                "image_used": False,
                "drive_used": False,
                "web_used": False,
            }
        ],
    )