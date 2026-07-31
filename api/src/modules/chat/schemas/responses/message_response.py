from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from src.modules.chat.enums.message_role import (
    MessageRole,
)


class MessageResponse(BaseModel):
    """
    Conversation message returned to the client.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID = Field(
        description="Message identifier.",
    )

    role: MessageRole = Field(
        description="Message role.",
    )

    content: str = Field(
        description="Message content.",
    )

    sources: list | dict | None = Field(
        default=None,
        description="Supporting sources associated with the assistant response.",
    )

    created_at: datetime = Field(
        description="Message creation timestamp.",
    )