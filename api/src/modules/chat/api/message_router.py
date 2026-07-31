from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
)
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.modules.authentication.dependencies import get_current_user
from src.modules.users.models.user_model import User

from src.modules.chat.schemas.responses.message_response import (
    MessageResponse,
)
from src.modules.chat.services.message_service import (
    MessageService,
)

router = APIRouter(
    prefix="/conversations",
    tags=["Messages"],
)


# ==========================================================
# Dependency
# ==========================================================

def get_message_service(
    db: Session = Depends(get_db),
) -> MessageService:
    """
    Returns a MessageService instance.
    """
    return MessageService(db)


# ==========================================================
# Conversation Messages
# ==========================================================

@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse],
    summary="Get Conversation Messages",
    description="Retrieve the complete message history for a conversation.",
)
async def get_messages(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    service: MessageService = Depends(get_message_service),
) -> list[MessageResponse]:

    return await service.get_history(
        conversation_id=str(conversation_id),
        user_id=current_user.id,
    )