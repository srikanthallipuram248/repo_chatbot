from __future__ import annotations

import json
import traceback
from asyncio import CancelledError

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.modules.authentication.dependencies import get_current_user
from src.modules.chat.schemas.requests.chat_request import ChatRequest
from src.modules.chat.schemas.responses.chat_response import ChatResponse
from src.modules.chat.services.chat_service import ChatService
from src.modules.users.models.user_model import User

from src.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


# ==========================================================
# Dependency
# ==========================================================

def get_chat_service(
    db: Session = Depends(get_db),
) -> ChatService:
    return ChatService(db)


# ==========================================================
# Normal Chat
# ==========================================================

@router.post(
    "",
    response_model=ChatResponse,
    summary="Chat with AI",
    description="Generate an AI response using conversation history and uploaded documents.",
)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
) -> ChatResponse:

    return await service.chat(
        conversation_id=request.conversation_id,
        question=request.message,
        user_id=current_user.id,
        document_ids=request.document_ids,
        repository_id=request.repository_id,
        web_search=request.web_search,
    )


# ==========================================================
# Streaming Chat (SSE)
# ==========================================================

@router.post(
    "/stream",
    summary="Stream AI response",
    description="Stream AI tokens using Server-Sent Events (SSE).",
)
async def stream_chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
) -> StreamingResponse:

    async def event_generator():
        print("\n========== STREAM REQUEST ==========")
        print("Conversation:", request.conversation_id)
        print("Message:", request.message)
        print("====================================\n")

        logger.debug("Chat stream started.")

        try:

            async for event in service.stream_chat(
                conversation_id=request.conversation_id,
                question=request.message,
                user_id=current_user.id,
                document_ids=request.document_ids,
                repository_id=request.repository_id,
                web_search=request.web_search,
            ):

                event_type = event.get("type")

                logger.debug(
                    "Streaming event received: %s",
                    event_type,
                )

                # ------------------------------------------
                # Token
                # ------------------------------------------

                if event_type == "token":

                    content = event.get("content", "")

                    payload = "\n".join(
                        f"data: {line}"
                        for line in str(content).splitlines()
                    )

                    yield (
                        f"event: token\n"
                        f"{payload}\n\n"
                    )

                # ------------------------------------------
                # Sources
                # ------------------------------------------

                elif event_type == "sources":

                    content = jsonable_encoder(
                        event.get("content", [])
                    )

                    yield (
                        "event: sources\n"
                        f"data: {json.dumps(content)}\n\n"
                    )

                # ------------------------------------------
                # Metadata
                # ------------------------------------------

                elif event_type == "metadata":

                    yield (
                        "event: metadata\n"
                        f"data: {json.dumps(event.get('content', {}))}\n\n"
                    )

                # ------------------------------------------
                # Done
                # ------------------------------------------

                elif event_type == "done":

                    yield (
                        "event: done\n"
                        "data: [DONE]\n\n"
                    )

        except CancelledError:

            logger.info("Streaming cancelled by client.")

        except Exception as exc:

            traceback.print_exc()
            logger.exception("Streaming chat failed.")

            yield (
                "event: error\n"
                f"data: {json.dumps({'message': str(exc)})}\n\n"
            )

        finally:

            logger.debug("Chat stream finished.")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream; charset=utf-8",
        headers={
            "Content-Type": "text/event-stream; charset=utf-8",
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )