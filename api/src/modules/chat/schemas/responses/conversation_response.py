from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class ConversationResponse(BaseModel):
    """
    Conversation response returned to the client.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID = Field(
        description="Conversation identifier.",
    )

    title: str = Field(
        description="Conversation title.",
    )

    created_at: datetime = Field(
        description="Conversation creation timestamp.",
    )

    updated_at: datetime = Field(
        description="Conversation last updated timestamp.",
    )