"""Configuration logging helpers."""

from __future__ import annotations

import os

import structlog

from app.config.constants import DEPRECATED_ENV_VARS
from app.config.settings import Settings
from app.config.summary import configuration_summary
from app.config.utils import redact_mapping

logger = structlog.get_logger(__name__)


def log_configuration_loaded(settings: Settings) -> None:
    """Log a redacted configuration snapshot."""
    logger.info(
        "configuration_loaded",
        environment=settings.environment,
        summary=configuration_summary(settings).as_dict(),
    )


def log_feature_flags(settings: Settings) -> None:
    """Log enabled feature flags."""
    logger.info("feature_flags_loaded", enabled=settings.feature_flags.enabled_flags())


def log_deprecated_settings() -> None:
    """Log warnings for deprecated environment variable names."""
    for old_name, new_name in DEPRECATED_ENV_VARS.items():
        if old_name in os.environ:
            logger.warning("deprecated_environment_variable", old_name=old_name, new_name=new_name)


def redacted_settings(settings: Settings) -> dict[str, object]:
    """Return settings as a redacted dictionary suitable for debug logs."""
    return redact_mapping(settings.model_dump(mode="json"))
