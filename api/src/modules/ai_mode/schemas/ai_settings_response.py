"""
AI Settings Response Schemas
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AISettingsResponse(BaseModel):
    """
    AI settings response.
    """

    id: int

    user_id: int

    enabled: bool

    provider: str

    model: str

    temperature: float

    max_tokens: int

    daily_token_limit: int

    monthly_token_limit: int

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )