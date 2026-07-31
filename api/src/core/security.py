"""
Security Utilities

This module provides:

- Password hashing
- Password verification
- JWT access token generation
- JWT refresh token generation
- JWT token decoding
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from src.core.config import settings


# ==========================================================
# Password Hashing
# ==========================================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)


def hash_password(password: str) -> str:
    """
    Hash a plain-text password.
    """
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a password against its hash.
    """
    return pwd_context.verify(
        plain_password,
        hashed_password,
    )


# ==========================================================
# JWT Token Creation
# ==========================================================

def _create_token(
    *,
    subject: str,
    token_type: str,
    expires_delta: timedelta,
) -> str:
    """
    Internal helper for creating JWT tokens.
    """

    now = datetime.now(timezone.utc)

    payload = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }

    return jwt.encode(
        payload,
        settings.auth.JWT_SECRET_KEY,
        algorithm=settings.auth.JWT_ALGORITHM,
    )


def create_access_token(
    subject: str,
) -> str:
    """
    Create JWT access token.
    """

    return _create_token(
        subject=subject,
        token_type="access",
        expires_delta=timedelta(
            minutes=settings.auth.ACCESS_TOKEN_EXPIRE_MINUTES,
        ),
    )


def create_refresh_token(
    subject: str,
) -> str:
    """
    Create JWT refresh token.
    """

    return _create_token(
        subject=subject,
        token_type="refresh",
        expires_delta=timedelta(
            days=settings.auth.REFRESH_TOKEN_EXPIRE_DAYS,
        ),
    )


# ==========================================================
# JWT Token Verification
# ==========================================================

def decode_token(
    token: str,
) -> dict[str, Any]:
    """
    Decode and validate JWT token.

    Raises:
        JWTError: If the token is invalid or expired.
    """

    return jwt.decode(
        token,
        settings.auth.JWT_SECRET_KEY,
        algorithms=[
            settings.auth.JWT_ALGORITHM,
        ],
    )


def get_token_subject(
    token: str,
) -> str:
    """
    Extract the user ID (subject) from a JWT token.
    """

    payload = decode_token(token)

    subject = payload.get("sub")

    if subject is None:
        raise JWTError(
            "Token subject missing."
        )

    return subject


# ==========================================================
# JWT Validation
# ==========================================================

def is_token_valid(
    token: str,
) -> bool:
    """
    Check whether a JWT token is valid.
    """

    try:
        decode_token(token)
        return True

    except JWTError:
        return False