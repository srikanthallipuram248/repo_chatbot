from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)
from src.modules.repositories.models.repository_model import (
    RepositoryModel,
)


class RepositoryRepository:
    """
    Database repository for RepositoryModel.

    Responsibilities:
        - CRUD
        - lifecycle status
        - processing progress
        - repository metadata persistence

    Business/processing logic belongs to service classes.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.db = db

    # ============================================================
    # Create
    # ============================================================

    def create(
        self,
        repository: RepositoryModel,
    ) -> RepositoryModel:
        """
        Create and persist a repository.
        """

        self.db.add(repository)

        return self._commit(
            repository,
        )

    # ============================================================
    # Get
    # ============================================================

    def get_by_id(
        self,
        repository_id: UUID,
    ) -> RepositoryModel | None:
        """
        Get repository by UUID.
        """

        stmt = (
            select(RepositoryModel)
            .where(
                RepositoryModel.id == repository_id,
            )
        )

        return self.db.scalar(
            stmt,
        )

    def get_by_source_url(
        self,
        source_url: str,
    ) -> RepositoryModel | None:
        """
        Get repository by source URL.
        """

        stmt = (
            select(RepositoryModel)
            .where(
                RepositoryModel.source_url == source_url,
            )
        )

        return self.db.scalar(
            stmt,
        )

    # ============================================================
    # List
    # ============================================================

    def list(
        self,
    ) -> list[RepositoryModel]:
        """
        Return repositories ordered by name.
        """

        stmt = (
            select(RepositoryModel)
            .order_by(
                RepositoryModel.name.asc(),
            )
        )

        return list(
            self.db.scalars(
                stmt,
            ).all()
        )

    # ============================================================
    # Update
    # ============================================================

    def update(
        self,
        repository: RepositoryModel,
    ) -> RepositoryModel:
        """
        Persist repository changes.
        """

        return self._commit(
            repository,
        )

    # ============================================================
    # Status
    # ============================================================

    def update_status(
        self,
        repository_id: UUID,
        status: RepositoryStatus,
    ) -> RepositoryModel | None:
        """
        Update only repository lifecycle status.
        """

        repository = self.get_by_id(
            repository_id,
        )

        if repository is None:
            return None

        repository.status = status.value

        return self._commit(
            repository,
        )

    # ============================================================
    # Progress
    # ============================================================

    def update_progress(
        self,
        repository_id: UUID,
        *,
        progress: int,
        current_step: str,
    ) -> RepositoryModel | None:
        """
        Update processing progress and current step.
        """

        repository = self.get_by_id(
            repository_id,
        )

        if repository is None:
            return None

        repository.progress = self._clamp_progress(
            progress,
        )

        repository.current_step = (
            self._normalize_step(
                current_step,
            )
        )

        return self._commit(
            repository,
        )

    # ============================================================
    # Status + Progress
    # ============================================================

    def update_status_and_progress(
        self,
        repository_id: UUID,
        *,
        status: RepositoryStatus,
        progress: int,
        current_step: str,
    ) -> RepositoryModel | None:
        """
        Update status, progress and current step together.

        This is the primary method used by the repository
        processing/indexing pipeline.

        The three fields are committed in one transaction so
        frontend polling always sees a consistent state.
        """

        repository = self.get_by_id(
            repository_id,
        )

        if repository is None:
            return None

        repository.status = status.value

        repository.progress = self._clamp_progress(
            progress,
        )

        repository.current_step = (
            self._normalize_step(
                current_step,
            )
        )

        return self._commit(
            repository,
        )

    # ============================================================
    # Local Path
    # ============================================================

    def update_local_path(
        self,
        repository_id: UUID,
        local_path: str,
    ) -> RepositoryModel | None:
        """
        Update repository local path.
        """

        repository = self.get_by_id(
            repository_id,
        )

        if repository is None:
            return None

        repository.local_path = (
            local_path.strip()
            if local_path
            else None
        )

        return self._commit(
            repository,
        )

    # ============================================================
    # Branch
    # ============================================================

    def update_branch(
        self,
        repository_id: UUID,
        branch: str,
    ) -> RepositoryModel | None:
        """
        Update repository branch.
        """

        repository = self.get_by_id(
            repository_id,
        )

        if repository is None:
            return None

        repository.branch = (
            branch.strip()
            if branch
            else None
        )

        return self._commit(
            repository,
        )

    # ============================================================
    # Delete
    # ============================================================

    def delete(
        self,
        repository: RepositoryModel,
    ) -> None:
        """
        Delete repository.
        """

        try:
            self.db.delete(
                repository,
            )

            self.db.commit()

        except SQLAlchemyError:
            self.db.rollback()
            raise

    # ============================================================
    # Helpers
    # ============================================================

    @staticmethod
    def _clamp_progress(
        progress: int,
    ) -> int:
        """
        Safely normalize progress to 0-100.
        """

        try:
            value = int(
                progress,
            )
        except (
            TypeError,
            ValueError,
        ):
            value = 0

        return max(
            0,
            min(
                100,
                value,
            ),
        )

    @staticmethod
    def _normalize_step(
        current_step: str,
    ) -> str:
        """
        Normalize status message for database storage.
        """

        if not current_step:
            return ""

        return str(
            current_step,
        ).strip()[:255]

    # ============================================================
    # Commit
    # ============================================================

    def _commit(
        self,
        repository: RepositoryModel,
    ) -> RepositoryModel:
        """
        Flush, commit and refresh the repository.
        """

        try:
            self.db.flush()

            self.db.commit()

            self.db.refresh(
                repository,
            )

            return repository

        except SQLAlchemyError:
            self.db.rollback()
            raise