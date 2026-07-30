"""Configuration loading orchestration."""

from __future__ import annotations

import structlog

from app.config.logging import log_configuration_loaded, log_deprecated_settings, log_feature_flags
from app.config.registry import ConfigurationRegistry
from app.config.settings import Settings
from app.config.summary import configuration_summary

logger = structlog.get_logger(__name__)


def load_configuration() -> Settings:
    """Load, validate, cache, and log runtime configuration."""
    registry = ConfigurationRegistry.instance()
    settings = registry.get_settings()
    log_deprecated_settings()
    log_configuration_loaded(settings)
    log_feature_flags(settings)
    logger.info("configuration_startup_summary", summary=configuration_summary(settings).render())
    return settings


def reload_configuration() -> Settings:
    """Reload configuration through the registry."""
    settings = ConfigurationRegistry.instance().reload()
    log_configuration_loaded(settings)
    logger.info("configuration_reloaded")
    return settings
