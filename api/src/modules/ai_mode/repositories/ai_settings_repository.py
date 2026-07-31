"""
AI Settings Repository
"""

from sqlalchemy.orm import Session

from src.modules.ai_mode.models.ai_settings_model import AISettings


class AISettingsRepository:
    """
    Repository for AI settings.
    """

    def get_by_user_id(
        self,
        db: Session,
        user_id: int,
    ) -> AISettings | None:
        """
        Get AI settings for a user.
        """
        return (
            db.query(AISettings)
            .filter(AISettings.user_id == user_id)
            .first()
        )

    def create(
        self,
        db: Session,
        ai_settings: AISettings,
    ) -> AISettings:
        """
        Create AI settings.
        """
        db.add(ai_settings)
        db.commit()
        db.refresh(ai_settings)

        return ai_settings

    def update(
        self,
        db: Session,
        ai_settings: AISettings,
    ) -> AISettings:
        """
        Update AI settings.
        """
        db.commit()
        db.refresh(ai_settings)

        return ai_settings

    def enable(
        self,
        db: Session,
        user_id: int,
    ) -> AISettings | None:
        """
        Enable AI mode.
        """
        settings = self.get_by_user_id(
            db=db,
            user_id=user_id,
        )

        if settings is None:
            return None

        settings.enabled = True

        db.commit()
        db.refresh(settings)

        return settings

    def disable(
        self,
        db: Session,
        user_id: int,
    ) -> AISettings | None:
        """
        Disable AI mode.
        """
        settings = self.get_by_user_id(
            db=db,
            user_id=user_id,
        )

        if settings is None:
            return None

        settings.enabled = False

        db.commit()
        db.refresh(settings)

        return settings

    def delete(
        self,
        db: Session,
        ai_settings: AISettings,
    ) -> None:
        """
        Delete AI settings.
        """
        db.delete(ai_settings)
        db.commit()