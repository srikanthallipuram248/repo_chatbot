from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.modules.repositories.models.repository_model import (
    RepositoryModel,
)


class RepositoryRepository:
    """
    Repository for repository persistence operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        repository: RepositoryModel,
    ) -> RepositoryModel:
        """
        Create a new repository.
        """

        self.db.add(repository)

        return self._commit(repository)

    def get_by_id(
        self,
        repository_id: UUID,
    ) -> RepositoryModel | None:
        """
        Return a repository by its identifier.
        """

        stmt = (
            select(RepositoryModel)
            .where(
                RepositoryModel.id == repository_id,
            )
        )

        return self.db.scalar(stmt)

    def get_by_source_url(
        self,
        source_url: str,
    ) -> RepositoryModel | None:
        """
        Return a repository by its source URL.
        """

        stmt = (
            select(RepositoryModel)
            .where(
                RepositoryModel.source_url == source_url,
            )
        )

        return self.db.scalar(stmt)

    def list(
        self,
    ) -> list[RepositoryModel]:
        """
        Return all repositories ordered by name.
        """

        stmt = (
            select(RepositoryModel)
            .order_by(
                RepositoryModel.name,
            )
        )

        return list(
            self.db.scalars(stmt).all(),
        )

    def update(
        self,
        repository: RepositoryModel,
    ) -> RepositoryModel:
        """
        Persist changes to a repository.
        """

        return self._commit(repository)

    def delete(
        self,
        repository: RepositoryModel,
    ) -> None:
        """
        Delete a repository.
        """

        try:

            self.db.delete(repository)

            self.db.commit()

        except SQLAlchemyError:

            self.db.rollback()

            raise

    def _commit(
        self,
        repository: RepositoryModel,
    ) -> RepositoryModel:
        """
        Commit the current transaction and refresh the repository.
        """

        try:

            self.db.flush()

            self.db.commit()

            self.db.refresh(repository)

            return repository

        except SQLAlchemyError:

            self.db.rollback()

            raise