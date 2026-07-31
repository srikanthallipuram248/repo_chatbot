from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class RenameConversationRequest(BaseModel):
    """
    Request to rename a conversation.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="New conversation title.",
        examples=["FastAPI Authentication"],
    )