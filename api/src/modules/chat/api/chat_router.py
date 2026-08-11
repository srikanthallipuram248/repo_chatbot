from __future__ import annotations

import json
import traceback
from asyncio import CancelledError

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.logging import get_logger

from src.modules.authentication.dependencies import get_current_user
from src.modules.chat.schemas.requests.chat_request import ChatRequest
from src.modules.chat.schemas.responses.chat_response import ChatResponse
from src.modules.chat.services.chat_service import ChatService
from src.modules.users.models.user_model import User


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
    description=(
        "Generate an AI response using conversation history "
        "and uploaded documents."
    ),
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
        image_ids=request.image_ids,
        repository_id=request.repository_id,
        web_search=request.web_search,
    )


# ==========================================================
# Streaming Chat (SSE)
# ==========================================================

@router.post(
    "/stream",
    summary="Stream AI response",
    description="Stream AI response using Server-Sent Events (SSE).",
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

        print("\n========== CHAT REQUEST DEBUG ==========")
        print("Conversation:", request.conversation_id)
        print("Message:", request.message)
        print("Document IDs:", request.document_ids)
        print("Image IDs:", request.image_ids)
        print("Repository ID:", request.repository_id)
        print("Web Search:", request.web_search)
        print("========================================\n")

        logger.debug(
            "Chat stream started | conversation=%s",
            request.conversation_id,
        )

        try:

            async for event in service.stream_chat(
                conversation_id=request.conversation_id,
                question=request.message,
                user_id=current_user.id,
                document_ids=request.document_ids,
                image_ids=request.image_ids,
                repository_id=request.repository_id,
                web_search=request.web_search,
            ):

                event_type = event.get("type")

                logger.debug(
                    "Streaming event received: %s",
                    event_type,
                )

                # ==================================================
                # TOKEN
                # ==================================================

                if event_type == "token":

                    content = event.get(
                        "content",
                        "",
                    )

                    payload = "\n".join(
                        f"data: {line}"
                        for line in str(content).splitlines()
                    )

                    yield (
                        "event: token\n"
                        f"{payload}\n\n"
                    )

                # ==================================================
                # SOURCES
                # ==================================================

                elif event_type == "sources":

                    sources = jsonable_encoder(
                        event.get(
                            "content",
                            [],
                        )
                    )

                    # IMPORTANT:
                    #
                    # Frontend expects:
                    #
                    # {
                    #     "sources": [...]
                    # }
                    #
                    # chatApi.ts reads:
                    #
                    # parsed.sources
                    #
                    # Therefore do NOT send the raw list directly.

                    payload = {
                        "sources": (
                            sources
                            if isinstance(
                                sources,
                                list,
                            )
                            else []
                        )
                    }

                    logger.debug(
                        "Sending sources event | count=%d",
                        len(payload["sources"]),
                    )

                    yield (
                        "event: sources\n"
                        f"data: {json.dumps(payload)}\n\n"
                    )

                # ==================================================
                # METADATA
                # ==================================================

                elif event_type == "metadata":

                    metadata = jsonable_encoder(
                        event.get(
                            "content",
                            {},
                        )
                    )

                    if not isinstance(
                        metadata,
                        dict,
                    ):
                        metadata = {}

                    yield (
                        "event: metadata\n"
                        f"data: {json.dumps(metadata)}\n\n"
                    )

                # ==================================================
                # DONE
                # ==================================================

                elif event_type == "done":

                    yield (
                        "event: done\n"
                        "data: [DONE]\n\n"
                    )

                # ==================================================
                # UNKNOWN EVENT
                # ==================================================

                else:

                    logger.warning(
                        "Unknown streaming event type: %s",
                        event_type,
                    )

        except CancelledError:

            logger.info(
                "Streaming cancelled by client."
            )

        except Exception as exc:

            traceback.print_exc()

            logger.exception(
                "Streaming chat failed."
            )

            error_payload = {
                "message": str(exc),
            }

            yield (
                "event: error\n"
                f"data: {json.dumps(error_payload)}\n\n"
            )

        finally:

            logger.debug(
                "Chat stream finished | conversation=%s",
                request.conversation_id,
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream; charset=utf-8",
        headers={
            "Content-Type": (
                "text/event-stream; charset=utf-8"
            ),
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )