"""Enterprise configuration package for ContextForge."""

from __future__ import annotations

import structlog

from app.config.base import ContextForgeSettings, FeatureFlagSettings
from app.config.loader import load_configuration, reload_configuration
from app.config.registry import ConfigurationRegistry
from app.config.settings import Settings, get_settings

logger = structlog.get_logger(__name__)

__all__ = [
    "ConfigurationRegistry",
    "ContextForgeSettings",
    "FeatureFlagSettings",
    "Settings",
    "get_settings",
    "load_configuration",
    "logger",
    "reload_configuration",
]
