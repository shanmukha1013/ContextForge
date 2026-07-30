"""Pydantic Settings v2 entrypoint for ContextForge configuration."""

from __future__ import annotations

import os

from pydantic_settings import BaseSettings, SettingsConfigDict
import structlog

from app.config.base import (
    APISettings,
    ApplicationSettings,
    ContextForgeSettings,
    DatabaseSettings,
    EmbeddingSettings,
    EvaluationSettings,
    FeatureFlagSettings,
    FutureAuthenticationSettings,
    LLMSettings,
    LoggingSettings,
    QdrantSettings,
    RedisSettings,
    RuntimeSettings,
    SecuritySettings,
    StorageSettings,
    TelemetrySettings,
    WorkerSettings,
)
from app.config.constants import CONFIG_ENV_PREFIX, CONFIG_NESTED_DELIMITER, DEFAULT_ENV_FILE
from app.config.environment import detect_environment, load_environment

logger = structlog.get_logger(__name__)


class Settings(ContextForgeSettings, BaseSettings):
    """Root Pydantic Settings object composed from focused configuration sections."""

    model_config = SettingsConfigDict(
        env_prefix=CONFIG_ENV_PREFIX,
        env_nested_delimiter=CONFIG_NESTED_DELIMITER,
        env_file=DEFAULT_ENV_FILE,
        case_sensitive=False,
        extra="ignore",
        validate_assignment=True,
    )

    application: ApplicationSettings = ApplicationSettings()
    api: APISettings = APISettings()
    database: DatabaseSettings = DatabaseSettings()
    redis: RedisSettings = RedisSettings()
    qdrant: QdrantSettings = QdrantSettings()
    storage: StorageSettings = StorageSettings()
    logging: LoggingSettings = LoggingSettings()
    security: SecuritySettings = SecuritySettings()
    telemetry: TelemetrySettings = TelemetrySettings()
    worker: WorkerSettings = WorkerSettings()
    llm: LLMSettings = LLMSettings()
    embedding: EmbeddingSettings = EmbeddingSettings()
    authentication: FutureAuthenticationSettings = FutureAuthenticationSettings()
    evaluation: EvaluationSettings = EvaluationSettings()
    feature_flags: FeatureFlagSettings = FeatureFlagSettings()
    runtime: RuntimeSettings = RuntimeSettings()


def build_settings() -> Settings:
    """Build a fresh settings object from environment sources."""
    load_environment()
    detected = detect_environment()
    os.environ.setdefault(f"{CONFIG_ENV_PREFIX}APPLICATION__ENVIRONMENT", detected.value)
    settings = Settings()
    logger.info("settings_built", environment=settings.environment)
    return settings


def get_settings() -> Settings:
    """Return cached settings from the configuration registry."""
    from app.config.registry import ConfigurationRegistry

    settings = ConfigurationRegistry.instance().get_settings()
    logger.debug("settings_requested")
    return settings
