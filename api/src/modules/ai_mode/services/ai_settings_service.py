"""
AI Settings Service
"""

from sqlalchemy.orm import Session

from src.modules.ai_mode.models.ai_settings_model import AISettings
from src.modules.ai_mode.repositories.ai_settings_repository import (
    AISettingsRepository,
)
from src.modules.ai_mode.repositories.ai_usage_repository import (
    AIUsageRepository,
)
from src.modules.ai_mode.schemas.ai_settings_request import (
    AISettingsUpdateRequest,
)
from src.modules.ai_mode.schemas.ai_usage_summary_response import (
    AIUsageSummaryResponse,
)

class AISettingsService:
    """
    Business logic for AI settings.
    """

    DEFAULT_PROVIDER = "groq"
    DEFAULT_MODEL = "llama-3.3-70b-versatile"
    DEFAULT_TEMPERATURE = 0.2
    DEFAULT_MAX_TOKENS = 2048
    DEFAULT_DAILY_LIMIT = 500_000
    DEFAULT_MONTHLY_LIMIT = 10_000_000

    SUPPORTED_PROVIDERS = {
        "groq",
        "openai",
        "gemini",
        "ollama",
    }

    def __init__(self):
        self.settings_repository = AISettingsRepository()
        self.usage_repository = AIUsageRepository()

    def get_or_create_settings(
        self,
        db: Session,
        user_id: int,
    ) -> AISettings:
        """
        Return AI settings for the user.
        If none exist, create default settings.
        """
        settings = self.settings_repository.get_by_user_id(
            db=db,
            user_id=user_id,
        )

        if settings:
            return settings

        settings = AISettings(
            user_id=user_id,
            enabled=True,
            provider=self.DEFAULT_PROVIDER,
            model=self.DEFAULT_MODEL,
            temperature=self.DEFAULT_TEMPERATURE,
            max_tokens=self.DEFAULT_MAX_TOKENS,
            daily_token_limit=self.DEFAULT_DAILY_LIMIT,
            monthly_token_limit=self.DEFAULT_MONTHLY_LIMIT,
        )

        return self.settings_repository.create(
            db=db,
            ai_settings=settings,
        )

    def enable_ai(
        self,
        db: Session,
        user_id: int,
    ) -> AISettings:
        """
        Enable AI mode.
        """
        self.get_or_create_settings(db, user_id)

        return self.settings_repository.enable(
            db=db,
            user_id=user_id,
        )

    def disable_ai(
        self,
        db: Session,
        user_id: int,
    ) -> AISettings:
        """
        Disable AI mode.
        """
        self.get_or_create_settings(db, user_id)

        return self.settings_repository.disable(
            db=db,
            user_id=user_id,
        )

    def update_provider(
        self,
        db: Session,
        user_id: int,
        provider: str,
    ) -> AISettings:
        """
        Update AI provider.
        """
        provider = provider.lower()

        if provider not in self.SUPPORTED_PROVIDERS:
            raise ValueError(
                f"Unsupported provider: {provider}"
            )

        settings = self.get_or_create_settings(
            db,
            user_id,
        )

        settings.provider = provider

        return self.settings_repository.update(
            db,
            settings,
        )

    def update_model(
        self,
        db: Session,
        user_id: int,
        model: str,
    ) -> AISettings:
        """
        Update AI model.
        """
        settings = self.get_or_create_settings(
            db,
            user_id,
        )

        settings.model = model

        return self.settings_repository.update(
            db,
            settings,
        )

    def update_temperature(
        self,
        db: Session,
        user_id: int,
        temperature: float,
    ) -> AISettings:
        """
        Update temperature.
        """
        if not 0 <= temperature <= 2:
            raise ValueError(
                "Temperature must be between 0 and 2."
            )

        settings = self.get_or_create_settings(
            db,
            user_id,
        )

        settings.temperature = temperature

        return self.settings_repository.update(
            db,
            settings,
        )

    def update_max_tokens(
        self,
        db: Session,
        user_id: int,
        max_tokens: int,
    ) -> AISettings:
        """
        Update maximum output tokens.
        """
        if max_tokens <= 0:
            raise ValueError(
                "max_tokens must be greater than zero."
            )

        settings = self.get_or_create_settings(
            db,
            user_id,
        )

        settings.max_tokens = max_tokens

        return self.settings_repository.update(
            db,
            settings,
        )

    def get_remaining_daily_tokens(
        self,
        db: Session,
        user_id: int,
    ) -> int:
        """
        Remaining daily tokens.
        """
        settings = self.get_or_create_settings(
            db,
            user_id,
        )

        used = self.usage_repository.get_daily_token_usage(
            db,
            user_id,
        )

        return max(
            settings.daily_token_limit - used,
            0,
        )

    def get_remaining_monthly_tokens(
        self,
        db: Session,
        user_id: int,
    ) -> int:
        """
        Remaining monthly tokens.
        """
        settings = self.get_or_create_settings(
            db,
            user_id,
        )

        used = self.usage_repository.get_monthly_token_usage(
            db,
            user_id,
        )

        return max(
            settings.monthly_token_limit - used,
            0,
        )



    def update_settings(
        self,
        db: Session,
        user_id: int,
        request: AISettingsUpdateRequest,
    ) -> AISettings:
        """
        Update AI settings.
        """
        settings = self.get_or_create_settings(
            db=db,
            user_id=user_id,
        )

        if request.enabled is not None:
            settings.enabled = request.enabled

        if request.provider is not None:
            provider = request.provider.lower()

            if provider not in self.SUPPORTED_PROVIDERS:
                raise ValueError(
                    f"Unsupported provider: {provider}"
                )

            settings.provider = provider

        if request.model is not None:
            settings.model = request.model

        if request.temperature is not None:
            settings.temperature = request.temperature

        if request.max_tokens is not None:
            settings.max_tokens = request.max_tokens

        if request.daily_token_limit is not None:
            settings.daily_token_limit = request.daily_token_limit

        if request.monthly_token_limit is not None:
            settings.monthly_token_limit = request.monthly_token_limit

        return self.settings_repository.update(
            db=db,
            ai_settings=settings,
        )


    def get_usage_summary(
        self,
        db: Session,
        user_id: int,
    ) -> AIUsageSummaryResponse:
        """
        Get AI usage summary.
        """

        settings = self.get_or_create_settings(
            db=db,
            user_id=user_id,
        )

        daily = self.usage_repository.get_daily_token_usage(
            db=db,
            user_id=user_id,
        )

        monthly = self.usage_repository.get_monthly_token_usage(
            db=db,
            user_id=user_id,
        )

        cost = self.usage_repository.get_total_cost(
            db=db,
            user_id=user_id,
        )

        return AIUsageSummaryResponse(
            daily_tokens=daily,
            monthly_tokens=monthly,
            remaining_daily_tokens=max(
                settings.daily_token_limit - daily,
                0,
            ),
            remaining_monthly_tokens=max(
                settings.monthly_token_limit - monthly,
                0,
            ),
            total_cost=cost,
        )