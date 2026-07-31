"""
Standard API Response Models

This module provides reusable response schemas for all API endpoints.
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field


# ==========================================================
# Generic Type
# ==========================================================

T = TypeVar("T")


# ==========================================================
# Error Response
# ==========================================================

class ErrorResponse(BaseModel):
    """
    Standard error object.
    """

    field: str | None = Field(
        default=None,
        description="Field that caused the error.",
    )

    message: str = Field(
        ...,
        description="Error message.",
    )


# ==========================================================
# API Response
# ==========================================================

class ApiResponse(BaseModel, Generic[T]):
    """
    Generic API response model.
    """

    success: bool = Field(
        default=True,
        description="Request status.",
    )

    message: str = Field(
        default="Success",
        description="Response message.",
    )

    data: T | None = Field(
        default=None,
        description="Response payload.",
    )

    errors: list[ErrorResponse] | None = Field(
        default=None,
        description="Validation or processing errors.",
    )


# ==========================================================
# Pagination
# ==========================================================

class Pagination(BaseModel):
    """
    Pagination metadata.
    """

    page: int

    page_size: int

    total_records: int

    total_pages: int


# ==========================================================
# Paginated Response
# ==========================================================

class PaginatedResponse(ApiResponse[T], Generic[T]):
    """
    Generic paginated response.
    """

    pagination: Pagination | None = None