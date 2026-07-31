"""
AI Usage Response Schemas
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class AIUsageResponse(BaseModel):
    """
    AI usage record.
    """

    id: int

    user_id: int

    conversation_id: str | None

    provider: str

    model: str

    prompt_tokens: int

    completion_tokens: int

    total_tokens: int

    estimated_cost: Decimal

    response_time_ms: int

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )