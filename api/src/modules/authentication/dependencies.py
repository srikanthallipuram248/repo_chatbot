"""
Authentication Dependencies
"""

from fastapi import Depends
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.security import HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.security import decode_token

from src.modules.users.models.user_model import User
from src.modules.users.repositories.user_repository import UserRepository


security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """
    Get authenticated user from JWT token.
    """

    token = credentials.credentials

    try:
        payload = decode_token(token)

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token.",
            )

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token expired or invalid.",
        )

    repository = UserRepository(db)

    user = repository.get_by_id(int(user_id))

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found.",
        )

    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Ensure the authenticated user is active.
    """

    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Inactive user.",
        )

    return current_user


def get_current_superuser(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """
    Ensure the authenticated user is a superuser.
    """

    if not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Insufficient permissions.",
        )

    return current_user