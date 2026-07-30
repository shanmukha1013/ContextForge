"""Thread-safe configuration cache for ContextForge."""

from __future__ import annotations

from dataclasses import dataclass, field
from threading import RLock

import structlog

from app.config.environment import load_environment
from app.config.settings import Settings, build_settings

logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class ConfigurationCache:
    """Cache the root settings object and support explicit invalidation."""

    _settings: Settings | None = None
    _lock: RLock = field(default_factory=RLock)

    def get(self) -> Settings:
        """Return cached settings, loading them lazily when absent."""
        with self._lock:
            if self._settings is None:
                self._settings = build_settings()
                logger.info("configuration_cache_loaded")
            return self._settings

    def clear(self) -> None:
        """Clear cached settings."""
        with self._lock:
            self._settings = None
            logger.info("configuration_cache_cleared")

    def invalidate(self) -> None:
        """Invalidate cached settings."""
        self.clear()
        logger.info("configuration_cache_invalidated")

    def reload(self) -> Settings:
        """Force reload settings from environment sources."""
        with self._lock:
            load_environment.cache_clear()
            self._settings = build_settings()
            logger.info("configuration_cache_reloaded")
            return self._settings
