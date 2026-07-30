"""FastAPI configuration dependency providers."""

from __future__ import annotations

from fastapi import Depends
import structlog

from app.config.base import (
    APISettings,
    DatabaseSettings,
    FeatureFlagSettings,
    LoggingSettings,
    QdrantSettings,
    RedisSettings,
)
from app.config.settings import Settings, get_settings

logger = structlog.get_logger(__name__)


def settings_dependency() -> Settings:
    """Return root settings as a FastAPI dependency."""
    logger.debug("settings_dependency_called")
    return get_settings()


def get_database_settings(settings: Settings = Depends(settings_dependency)) -> DatabaseSettings:
    """Return database settings."""
    return settings.database


def get_redis_settings(settings: Settings = Depends(settings_dependency)) -> RedisSettings:
    """Return Redis settings."""
    return settings.redis


def get_qdrant_settings(settings: Settings = Depends(settings_dependency)) -> QdrantSettings:
    """Return Qdrant settings."""
    return settings.qdrant


def get_api_settings(settings: Settings = Depends(settings_dependency)) -> APISettings:
    """Return API settings."""
    return settings.api


def get_logging_settings(settings: Settings = Depends(settings_dependency)) -> LoggingSettings:
    """Return logging settings."""
    return settings.logging


def get_feature_flags(settings: Settings = Depends(settings_dependency)) -> FeatureFlagSettings:
    """Return feature flag settings."""
    return settings.feature_flags
