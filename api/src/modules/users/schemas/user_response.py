"""
User Response Schemas
"""

from datetime import datetime

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import EmailStr


# ==========================================================
# User Response
# ==========================================================

class UserResponse(BaseModel):
    """
    User response model.
    """

    id: int

    first_name: str

    last_name: str

    full_name: str

    email: EmailStr

    is_active: bool

    is_superuser: bool

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# ==========================================================
# User List Response
# ==========================================================

class UserListResponse(BaseModel):
    """
    User list response.
    """

    users: list[UserResponse]

    total: int


# ==========================================================
# User Profile Response
# ==========================================================

class UserProfileResponse(BaseModel):
    """
    Logged-in user profile.
    """

    id: int

    first_name: str

    last_name: str

    full_name: str

    email: EmailStr

    is_active: bool

    is_superuser: bool

    model_config = ConfigDict(
        from_attributes=True
    )