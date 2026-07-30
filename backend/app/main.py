"""ASGI entrypoint for the ContextForge backend."""

from __future__ import annotations

import structlog

from app.config.loader import load_configuration
from app.core.application import create_application

logger = structlog.get_logger(__name__)


def create_app() -> object:
    """Application factory used by uvicorn and tests."""
    settings = load_configuration()
    logger.info("create_app_called", environment=settings.environment)
    return create_application(settings)
