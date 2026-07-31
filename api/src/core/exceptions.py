"""
Global Exception Handlers

Centralized exception handling for the entire application.
"""

import logging

from fastapi import FastAPI
from fastapi import Request
from fastapi import status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from sqlalchemy.exc import IntegrityError

from src.common.responses import ApiResponse
from src.common.responses import ErrorResponse


logger = logging.getLogger(__name__)


# ==========================================================
# Base Application Exception
# ==========================================================


class AppException(Exception):
    """
    Base exception for the application.
    """

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
    ) -> None:
        self.message = message
        self.status_code = status_code


# ==========================================================
# Authentication Exceptions
# ==========================================================


class UnauthorizedException(AppException):
    """
    Raised when authentication fails.
    """

    def __init__(self) -> None:
        super().__init__(
            message="Unauthorized.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class ForbiddenException(AppException):
    """
    Raised when the authenticated user lacks permission.
    """

    def __init__(self) -> None:
        super().__init__(
            message="Access denied.",
            status_code=status.HTTP_403_FORBIDDEN,
        )


# ==========================================================
# Resource Exceptions
# ==========================================================


class NotFoundException(AppException):
    """
    Raised when a requested resource does not exist.
    """

    def __init__(
        self,
        resource: str = "Resource",
    ) -> None:
        super().__init__(
            message=f"{resource} not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class ConflictException(AppException):
    """
    Raised when a resource already exists or conflicts.
    """

    def __init__(
        self,
        message: str,
    ) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
        )


class BadRequestException(AppException):
    """
    Raised when the request is invalid.
    """

    def __init__(
        self,
        message: str,
    ) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
        )


# ==========================================================
# Exception Registration
# ==========================================================


def register_exception_handlers(
    app: FastAPI,
) -> None:
    """
    Register all exception handlers.
    """

    # ------------------------------------------------------
    # Application Exceptions
    # ------------------------------------------------------

    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request,
        exc: AppException,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=ApiResponse(
                success=False,
                message=exc.message,
            ).model_dump(),
        )

    # ------------------------------------------------------
    # Validation Errors
    # ------------------------------------------------------

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:

        errors = []

        for error in exc.errors():

            field = ".".join(
                str(item)
                for item in error["loc"]
                if item != "body"
            )

            errors.append(
                ErrorResponse(
                    field=field,
                    message=error["msg"],
                )
            )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ApiResponse(
                success=False,
                message="Validation failed.",
                errors=errors,
            ).model_dump(),
        )

    # ------------------------------------------------------
    # Database Errors
    # ------------------------------------------------------

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(
        request: Request,
        exc: IntegrityError,
    ) -> JSONResponse:

        logger.exception(
            "Database integrity error.",
            exc_info=exc,
        )

        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=ApiResponse(
                success=False,
                message="Database integrity error.",
            ).model_dump(),
        )

    # ------------------------------------------------------
    # Unknown Exceptions
    # ------------------------------------------------------

    @app.exception_handler(Exception)
    async def global_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:

        logger.exception(
            "Unhandled application exception.",
            exc_info=exc,
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ApiResponse(
                success=False,
                message="Internal Server Error.",
            ).model_dump(),
        )