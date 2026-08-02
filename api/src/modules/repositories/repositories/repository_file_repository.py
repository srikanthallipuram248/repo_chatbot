from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)


class RepositoryFileRepository:

    def __init__(self, db: Session):
        self.db = db

    def _commit(self) -> None:
        try:
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def create(
        self,
        file: RepositoryFileModel,
    ) -> RepositoryFileModel:

        self.db.add(file)

        self._commit()

        self.db.refresh(file)

        return file

    def create_many(
        self,
        files: list[RepositoryFileModel],
    ) -> None:

        if not files:
            return

        self.db.add_all(files)

        self._commit()

    # -------------------------------------------------------
    # Existing Method
    # -------------------------------------------------------

    def get_by_repository(
        self,
        repository_id: UUID,
    ) -> list[RepositoryFileModel]:

        stmt = (
            select(RepositoryFileModel)
            .where(
                RepositoryFileModel.repository_id == repository_id
            )
            .order_by(
                RepositoryFileModel.path
            )
        )

        return list(
            self.db.scalars(stmt).all()
        )

    # -------------------------------------------------------
    # Alias Method (NEW)
    # -------------------------------------------------------

    def get_by_repository_id(
        self,
        repository_id: UUID,
    ) -> list[RepositoryFileModel]:
        """
        Alias for dashboard service compatibility.
        """

        return self.get_by_repository(
            repository_id,
        )

    # -------------------------------------------------------
    # Delete
    # -------------------------------------------------------

    def delete_by_repository(
        self,
        repository_id: UUID,
    ) -> None:

        stmt = (
            delete(RepositoryFileModel)
            .where(
                RepositoryFileModel.repository_id == repository_id
            )
        )

        try:
            self.db.execute(stmt)

            self._commit()

        except SQLAlchemyError:
            self.db.rollback()
            raise