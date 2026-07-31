from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class CreateConversationRequest(BaseModel):
    """
    Request to create a conversation.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional conversation title.",
        examples=["Python Interview Preparation"],
    )