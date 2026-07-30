"""Structured logging configuration using structlog."""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


def configure_logging(log_level: str, log_format: str = "json") -> None:
    """Configure stdlib logging and structlog processors."""
    timestamper = structlog.processors.TimeStamper(fmt="iso", utc=True)
    renderer = (
        structlog.dev.ConsoleRenderer()
        if log_format.lower() == "console"
        else structlog.processors.JSONRenderer()
    )
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level.upper(),
        force=True,
    )
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_log_level,
            structlog.stdlib.add_logger_name,
            timestamper,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(_level_number(log_level)),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    structlog.get_logger(__name__).info(
        "logging_configured",
        log_level=log_level.upper(),
        log_format=log_format.lower(),
    )


def _level_number(log_level: str) -> int:
    """Resolve a logging level name to its numeric value."""
    value: Any = logging.getLevelName(log_level.upper())
    if isinstance(value, int):
        return value
    return logging.INFO
