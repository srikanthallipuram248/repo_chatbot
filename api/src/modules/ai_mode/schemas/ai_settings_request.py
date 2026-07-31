"""
AI Settings Request Schemas
"""

from pydantic import BaseModel, ConfigDict, Field


class AISettingsUpdateRequest(BaseModel):
    """
    Request schema for updating AI settings.
    """

    enabled: bool | None = None

    provider: str | None = None

    model: str | None = None

    temperature: float | None = Field(
        default=None,
        ge=0,
        le=2,
    )

    max_tokens: int | None = Field(
        default=None,
        gt=0,
    )

    daily_token_limit: int | None = Field(
        default=None,
        gt=0,
    )

    monthly_token_limit: int | None = Field(
        default=None,
        gt=0,
    )

    model_config = ConfigDict(
        extra="forbid",
    )