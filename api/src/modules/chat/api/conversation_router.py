from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    status,
)
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.modules.authentication.dependencies import get_current_user
from src.modules.users.models.user_model import User

from src.modules.chat.schemas.requests.create_conversation_request import (
    CreateConversationRequest,
)
from src.modules.chat.schemas.requests.rename_conversation_request import (
    RenameConversationRequest,
)
from src.modules.chat.schemas.responses.conversation_response import (
    ConversationResponse,
)
from src.modules.chat.services.conversation_service import (
    ConversationService,
)

router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)


# ==========================================================
# Dependency
# ==========================================================

def get_conversation_service(
    db: Session = Depends(get_db),
) -> ConversationService:
    """
    Returns a ConversationService instance.
    """
    return ConversationService(db)


# ==========================================================
# Create Conversation
# ==========================================================

@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Conversation",
    description="Create a new conversation for the authenticated user.",
)
async def create_conversation(
    request: CreateConversationRequest,
    current_user: User = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
) -> ConversationResponse:

    return await service.create(
        user_id=current_user.id,
        title=request.title or "New Conversation",
    )


# ==========================================================
# List Conversations
# ==========================================================

@router.get(
    "",
    response_model=list[ConversationResponse],
    summary="List Conversations",
    description="Retrieve all conversations belonging to the authenticated user.",
)
async def list_conversations(
    current_user: User = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
) -> list[ConversationResponse]:

    return await service.get_all(
        user_id=current_user.id,
    )


# ==========================================================
# Get Conversation
# ==========================================================

@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
    summary="Get Conversation",
    description="Retrieve a conversation by its ID.",
)
async def get_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
) -> ConversationResponse:

    return await service.get_by_id(
        conversation_id=str(conversation_id),
        user_id=current_user.id,
    )


# ==========================================================
# Rename Conversation
# ==========================================================

@router.patch(
    "/{conversation_id}",
    response_model=ConversationResponse,
    summary="Rename Conversation",
    description="Rename an existing conversation.",
)
async def rename_conversation(
    conversation_id: UUID,
    request: RenameConversationRequest,
    current_user: User = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
) -> ConversationResponse:

    return await service.rename(
        conversation_id=str(conversation_id),
        user_id=current_user.id,
        title=request.title,
    )


# ==========================================================
# Delete Conversation
# ==========================================================

@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Conversation",
    description="Delete a conversation and all associated messages.",
)
async def delete_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
) -> None:

    await service.delete(
        conversation_id=str(conversation_id),
        user_id=current_user.id,
    )