from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    """
    Generic incoming chat request.

    The request carries the user's message plus optional,
    application-controlled resource scopes.

    The message itself remains completely free-form. No
    question-specific routing rules belong in this schema.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    conversation_id: str = Field(
        ...,
        min_length=36,
        max_length=36,
        description="Conversation UUID.",
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=50000,
        description="User message.",
    )

    # ==========================================================
    # Optional knowledge scopes
    # ==========================================================

    document_ids: list[int] | None = Field(
        default=None,
        description=(
            "Optional document IDs explicitly selected by "
            "the application/user."
        ),
    )

    image_ids: list[int] | None = Field(
        default=None,
        description=(
            "Optional image IDs explicitly selected by "
            "the application/user."
        ),
    )

    repository_id: str | None = Field(
        default=None,
        description=(
            "Optional repository UUID explicitly selected "
            "for repository-aware requests."
        ),
    )

    database_connection_id: str | None = Field(
        default=None,
        min_length=1,
        description=(
            "Optional connected database identifier. "
            "Required when a database capability is selected."
        ),
    )

    # ==========================================================
    # Web
    # ==========================================================

    web_search: bool = Field(
        default=False,
        description=(
            "Enable web search for this request."
        ),
    )

    # ==========================================================
    # Compatibility / UI action
    # ==========================================================

    action: Literal[
        "ask",
        "explain_ai",
        "search_web",
        "enhance",
    ] = Field(
        default="ask",
        description="Optional UI/request action.",
    )