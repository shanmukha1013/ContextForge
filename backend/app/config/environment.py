"""Environment detection and dotenv loading for ContextForge."""

from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv
import structlog

from app.config.constants import DEFAULT_ENV_FILE, EnvironmentName
from app.config.exceptions import UnsupportedEnvironment

logger = structlog.get_logger(__name__)


@lru_cache(maxsize=1)
def load_environment() -> None:
    """Load environment variables from the configured dotenv file when present."""
    env_file = Path(os.getenv("CONTEXTFORGE_ENV_FILE", DEFAULT_ENV_FILE))
    if env_file.exists():
        load_dotenv(env_file, override=False)
        logger.info("environment_file_loaded", path=str(env_file))
        return
    logger.info("environment_file_not_found", path=str(env_file))


def detect_environment() -> EnvironmentName:
    """Detect the active environment profile from common environment variables."""
    raw_value = (
        os.getenv("CONTEXTFORGE_ENVIRONMENT")
        or os.getenv("ENVIRONMENT")
        or os.getenv("APP_ENV")
        or os.getenv("ENV")
        or EnvironmentName.LOCAL.value
    )
    normalized = raw_value.strip().lower()
    try:
        environment = EnvironmentName(normalized)
    except ValueError as exc:
        raise UnsupportedEnvironment(
            "unsupported environment profile",
            {"environment": raw_value, "supported": [item.value for item in EnvironmentName]},
        ) from exc
    logger.info("environment_detected", environment=environment.value)
    return environment


def is_cloud_environment() -> bool:
    """Return whether cloud provider signals are present."""
    cloud_markers = ("AWS_REGION", "AZURE_CLIENT_ID", "GOOGLE_CLOUD_PROJECT")
    result = any(os.getenv(marker) for marker in cloud_markers)
    logger.debug("cloud_environment_detected", result=result)
    return result


def is_kubernetes_environment() -> bool:
    """Return whether Kubernetes service environment variables are present."""
    result = os.getenv("KUBERNETES_SERVICE_HOST") is not None
    logger.debug("kubernetes_environment_detected", result=result)
    return result
