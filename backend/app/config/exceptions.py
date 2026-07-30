"""Configuration-specific exception types."""

from __future__ import annotations

from typing import Any

import structlog

logger = structlog.get_logger(__name__)


class ConfigurationError(Exception):
    """Base exception for configuration failures."""

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        """Initialize a configuration exception."""
        super().__init__(message)
        self.message = message
        self.details = details or {}
        logger.debug("configuration_error_created", message=message, details=self.details)


class MissingEnvironmentVariable(ConfigurationError):
    """Raised when a required environment variable is missing."""


class InvalidConfiguration(ConfigurationError):
    """Raised when configuration values are invalid."""


class UnsupportedEnvironment(ConfigurationError):
    """Raised when an unsupported environment profile is selected."""


class ValidationFailure(ConfigurationError):
    """Raised when startup configuration validation fails."""
