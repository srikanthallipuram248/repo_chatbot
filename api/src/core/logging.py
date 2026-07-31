"""
Application Logging Configuration
"""

from __future__ import annotations
from src.core.security import settings

import logging
import sys


def setup_logging() -> None:
    """
    Configure application logging.
    """

    logging.basicConfig(
        level=settings.logging.LOG_LEVEL,
        format=(
            "%(asctime)s | "
            "%(levelname)-8s | "
            "%(name)s | "
            "%(message)s"
        ),
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
        force=True,
    )


def get_logger(name: str) -> logging.Logger:
    """
    Return a configured logger instance.
    """

    return logging.getLogger(name)