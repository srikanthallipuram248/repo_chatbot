"""
User Repository

Handles all database operations related to users.
"""

from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.users.models.user_model import User


class UserRepository:
    """
    Repository for User model.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.db = db

    # ==========================================================
    # Create
    # ==========================================================

    def create(
        self,
        user: User,
    ) -> User:
        """
        Create a new user.
        """

        self.db.add(user)

        try:
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        self.db.refresh(user)

        return user

    # ==========================================================
    # Get by ID
    # ==========================================================

    def get_by_id(
        self,
        user_id: int,
    ) -> User | None:
        """
        Get user by ID.
        """

        statement = (
            select(User)
            .where(User.id == user_id)
        )

        return self.db.scalar(statement)

    # ==========================================================
    # Get by Email
    # ==========================================================

    def get_by_email(
        self,
        email: str,
    ) -> User | None:
        """
        Get user by email.
        """

        statement = (
            select(User)
            .where(User.email == email)
        )

        return self.db.scalar(statement)

    # ==========================================================
    # Get All Users
    # ==========================================================

    def get_all(
        self,
    ) -> list[User]:
        """
        Get all users.
        """

        statement = (
            select(User)
            .order_by(User.id.desc())
        )

        return list(
            self.db.scalars(statement).all()
        )

    # ==========================================================
    # Update
    # ==========================================================

    def update(
        self,
        user: User,
    ) -> User:
        """
        Update user.
        """

        try:
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        self.db.refresh(user)

        return user

    # ==========================================================
    # Delete
    # ==========================================================

    def delete(
        self,
        user: User,
    ) -> None:
        """
        Delete user.
        """

        self.db.delete(user)

        try:
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

    # ==========================================================
    # Exists
    # ==========================================================

    def exists_by_email(
        self,
        email: str,
    ) -> bool:
        """
        Check whether a user exists.
        """

        return (
            self.get_by_email(email)
            is not None
        )

    # ==========================================================
    # Count
    # ==========================================================

    def count(
        self,
    ) -> int:
        """
        Count total users.
        """

        statement = (
            select(func.count())
            .select_from(User)
        )

        return self.db.scalar(statement) or 0
    