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
    Conversation message returned to frontend.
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
        description="Supporting sources.",
    )

    # NEW
    message_metadata: dict | None = Field(
        default=None,
        description="Additional metadata for repository, image, document, etc.",
    )

    created_at: datetime = Field(
        description="Creation time.",
    )