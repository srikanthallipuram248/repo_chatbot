"""
AI Mode Router
"""

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.modules.ai_mode.schemas.ai_settings_request import (
    AISettingsUpdateRequest,
)
from src.modules.ai_mode.schemas.ai_settings_response import (
    AISettingsResponse,
)
from src.modules.ai_mode.schemas.ai_usage_summary_response import (
    AIUsageSummaryResponse,
)
from src.modules.ai_mode.services.ai_settings_service import (
    AISettingsService,
)

from src.modules.authentication.dependencies import (
    get_current_user
)

from src.modules.users.models.user_model import User

router = APIRouter(
    prefix="/ai-mode",
    tags=["AI Mode"],
)

service = AISettingsService()


@router.get(
    "/settings",
    response_model=AISettingsResponse,
)
def get_ai_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get current user's AI settings.
    """
    return service.get_or_create_settings(
        db=db,
        user_id=current_user.id,
    )


@router.patch(
    "/settings",
    response_model=AISettingsResponse,
)
def update_ai_settings(
    request: AISettingsUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update AI settings.
    """
    return service.update_settings(
        db=db,
        user_id=current_user.id,
        request=request,
    )


@router.get(
    "/usage",
    response_model=AIUsageSummaryResponse,
)
def get_usage_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get AI usage summary.
    """
    return service.get_usage_summary(
        db=db,
        user_id=current_user.id,
    )