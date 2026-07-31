from __future__ import annotations

from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.modules.repositories.models.repository_analysis_model import (
    RepositoryAnalysisModel,
)


class RepositoryAnalysisRepository:
    """
    Repository for repository analysis persistence.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        repository_id: UUID,
        analysis: dict[str, object],
        ai_summary: str | None = None,
    ) -> RepositoryAnalysisModel:
        """
        Create repository analysis.
        """

        entity = RepositoryAnalysisModel(
            repository_id=repository_id,
            analysis=analysis,
            ai_summary=ai_summary,
        )

        self.db.add(entity)

        return self._commit(entity)

    def get_by_repository_id(
        self,
        repository_id: UUID,
    ) -> RepositoryAnalysisModel | None:
        """
        Get repository analysis by repository id.
        """

        return (
            self.db.query(
                RepositoryAnalysisModel,
            )
            .filter(
                RepositoryAnalysisModel.repository_id
                == repository_id,
            )
            .one_or_none()
        )

    def update_analysis(
        self,
        repository_id: UUID,
        analysis: dict[str, object],
    ) -> RepositoryAnalysisModel | None:
        """
        Update repository analysis JSON.
        """

        entity = self.get_by_repository_id(
            repository_id,
        )

        if entity is None:
            return None

        entity.analysis = analysis

        return self._commit(entity)

    def update_summary(
        self,
        repository_id: UUID,
        summary: str,
    ) -> RepositoryAnalysisModel | None:
        """
        Update AI generated repository summary.
        """

        entity = self.get_by_repository_id(
            repository_id,
        )

        if entity is None:
            return None

        entity.ai_summary = summary

        return self._commit(entity)

    def delete(
        self,
        repository_id: UUID,
    ) -> bool:
        """
        Delete repository analysis.
        """

        entity = self.get_by_repository_id(
            repository_id,
        )

        if entity is None:
            return False

        try:

            self.db.delete(entity)

            self.db.commit()

            return True

        except SQLAlchemyError:

            self.db.rollback()

            raise

    def _commit(
        self,
        entity: RepositoryAnalysisModel,
    ) -> RepositoryAnalysisModel:
        """
        Commit transaction and refresh entity.
        """

        try:

            self.db.flush()

            self.db.commit()

            self.db.refresh(entity)

            return entity

        except SQLAlchemyError:

            self.db.rollback()

            raise