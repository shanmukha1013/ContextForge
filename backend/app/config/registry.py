"""Singleton configuration registry with lazy loading and reload support."""

from __future__ import annotations

from threading import RLock

import structlog

from app.config.cache import ConfigurationCache
from app.config.settings import Settings
from app.config.validation import validate_settings

logger = structlog.get_logger(__name__)


class ConfigurationRegistry:
    """Thread-safe singleton registry for runtime configuration."""

    _instance: "ConfigurationRegistry | None" = None
    _instance_lock = RLock()

    def __init__(self) -> None:
        """Initialize the registry."""
        self._cache = ConfigurationCache()
        self._lock = RLock()
        logger.info("configuration_registry_initialized")

    @classmethod
    def instance(cls) -> "ConfigurationRegistry":
        """Return the singleton registry instance."""
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    def get_settings(self) -> Settings:
        """Return validated cached settings."""
        with self._lock:
            settings = self._cache.get()
            validate_settings(settings)
            return settings

    def reload(self) -> Settings:
        """Reload and validate settings."""
        with self._lock:
            settings = self._cache.reload()
            validate_settings(settings)
            logger.info("configuration_registry_reloaded")
            return settings

    def clear(self) -> None:
        """Clear cached settings."""
        with self._lock:
            self._cache.clear()
            logger.info("configuration_registry_cleared")

    def invalidate(self) -> None:
        """Invalidate cached settings."""
        with self._lock:
            self._cache.invalidate()
            logger.info("configuration_registry_invalidated")
