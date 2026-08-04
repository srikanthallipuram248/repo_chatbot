from pydantic import BaseModel

from src.modules.chat.constants.chat_intents import (
    ChatIntent,
)


class IntentResult(BaseModel):

    intent: ChatIntent

    confidence: float

    reason: str