from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class ChatRequest(BaseModel):
    """
    Incoming chat request from the frontend.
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
        examples=[
            "550e8400-e29b-41d4-a716-446655440000"
        ],
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=50000,
        description="User message.",
        examples=[
            "Explain Retrieval-Augmented Generation."
        ],
    )

    # ==========================================================
    # Documents
    # ==========================================================

    document_ids: list[int] | None = Field(
        default=None,
        description="Optional list of document IDs to search.",
        examples=[[1, 5, 12]],
    )

    # ==========================================================
    # Images
    # ==========================================================

    image_ids: list[int] | None = Field(
        default=None,
        description="Optional list of uploaded image IDs to analyze.",
        examples=[[1, 2]],
    )

    # ==========================================================
    # Repository
    # ==========================================================

    repository_id: str | None = Field(
        default=None,
        description="Repository UUID for repository-aware chat.",
        examples=[
            "0e2467e6-1b9a-4996-b961-acc3d72578e5",
        ],
    )

    # ==========================================================
    # Web
    # ==========================================================

    web_search: bool = Field(
        default=False,
        description=(
            "Enable web search when no document answer "
            "is found."
        ),
    )

    # ==========================================================
    # Action
    # ==========================================================

    action: Literal[
        "ask",
        "explain_ai",
        "search_web",
        "enhance",
    ] = Field(
        default="ask",
        description="Requested chat action.",
    )