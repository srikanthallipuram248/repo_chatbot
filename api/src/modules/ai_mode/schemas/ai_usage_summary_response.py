"""
AI Usage Summary Response
"""

from pydantic import BaseModel


class AIUsageSummaryResponse(BaseModel):
    """
    Aggregated AI usage.
    """

    daily_tokens: int

    monthly_tokens: int

    remaining_daily_tokens: int

    remaining_monthly_tokens: int

    total_cost: float