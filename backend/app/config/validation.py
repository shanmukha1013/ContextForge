"""Startup validation for ContextForge configuration."""

from __future__ import annotations

from pathlib import Path

import structlog

from app.config.constants import EnvironmentName
from app.config.exceptions import InvalidConfiguration, MissingEnvironmentVariable, ValidationFailure
from app.config.settings import Settings

logger = structlog.get_logger(__name__)


def validate_settings(settings: Settings) -> None:
    """Validate settings across all configuration sections."""
    failures: list[str] = []
    failures.extend(_validate_production(settings))
    failures.extend(_validate_storage(settings.storage.base_path, settings.storage.create_directories))
    failures.extend(_validate_database(settings))
    failures.extend(_validate_feature_consistency(settings))
    if failures:
        logger.error("configuration_validation_failed", failures=failures)
        raise ValidationFailure("configuration validation failed", {"failures": failures})
    logger.info("configuration_validated", environment=settings.environment)


def _validate_production(settings: Settings) -> list[str]:
    """Validate production-only safety requirements."""
    failures: list[str] = []
    if settings.application.environment == EnvironmentName.PRODUCTION:
        if settings.application.debug:
            failures.append("debug must be disabled in production")
        secret_value = (
            settings.security.secret_key.get_secret_value() if settings.security.secret_key else None
        )
        if settings.security.secret_provider == "env" and not secret_value:
            failures.append("CONTEXTFORGE_SECURITY__SECRET_KEY is required in production")
    return failures


def _validate_storage(base_path: Path, create_directories: bool) -> list[str]:
    """Validate local storage path configuration."""
    if base_path.exists() and not base_path.is_dir():
        return [f"storage base path is not a directory: {base_path}"]
    if not base_path.exists() and not create_directories:
        return [f"storage base path does not exist: {base_path}"]
    return []


def _validate_database(settings: Settings) -> list[str]:
    """Validate database configuration."""
    failures: list[str] = []
    if settings.database.pool_size <= 0:
        failures.append("database pool size must be positive")
    if settings.database.dsn is None and settings.database.password is None:
        logger.warning("database_password_not_configured", environment=settings.environment)
    return failures


def _validate_feature_consistency(settings: Settings) -> list[str]:
    """Validate feature flags against dependent settings."""
    failures: list[str] = []
    if settings.feature_flags.enable_auth and not settings.authentication.enabled:
        failures.append("enable_auth requires authentication.enabled")
    if settings.feature_flags.enable_metrics and not settings.telemetry.metrics_enabled:
        failures.append("enable_metrics requires telemetry.metrics_enabled")
    return failures


def require_env(name: str, value: str | None) -> str:
    """Return an environment value or raise a descriptive exception."""
    if value is None or value == "":
        raise MissingEnvironmentVariable(f"missing required environment variable: {name}", {"name": name})
    return value


def assert_valid(condition: bool, message: str) -> None:
    """Raise an invalid configuration error when a condition is false."""
    if not condition:
        raise InvalidConfiguration(message)
