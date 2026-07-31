"""
Database Configuration

This module configures SQLAlchemy for the application.

Responsibilities:
- Create database engine
- Create session factory
- Define declarative base
- Provide FastAPI database dependency
"""

from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker

from src.core.config import settings


# ==========================================================
# Database Engine
# ==========================================================

engine = create_engine(
    settings.database.DATABASE_URL,
    echo=settings.database.DB_ECHO,
    future=True,
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_size=settings.database.DB_POOL_SIZE,
    max_overflow=settings.database.DB_MAX_OVERFLOW,
    pool_timeout=settings.database.DB_POOL_TIMEOUT,
)


# ==========================================================
# Session Factory
# ==========================================================

SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


# ==========================================================
# Base Model
# ==========================================================

class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.
    """
    pass


# ==========================================================
# Database Dependency
# ==========================================================

def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session.

    Example:
        db: Session = Depends(get_db)
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()