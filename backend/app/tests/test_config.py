"""Tests for the enterprise configuration framework."""

from __future__ import annotations

import pytest
import structlog

from app.config.constants import EnvironmentName
from app.config.environment import detect_environment
from app.config.exceptions import UnsupportedEnvironment, ValidationFailure
from app.config.registry import ConfigurationRegistry
from app.config.settings import Settings
from app.config.summary import configuration_summary
from app.config.utils import mask_secret, parse_bool, parse_byte_size, parse_duration_seconds
from app.config.validation import validate_settings

logger = structlog.get_logger(__name__)


def test_settings_are_composed_from_typed_sections() -> None:
    """Settings should expose typed sections and compatibility aliases."""
    settings = Settings(
        application={"name": "ContextForge", "environment": "testing"},
        api={"port": 9000},
        database={"password": "secret"},
    )
    assert settings.application.name == "ContextForge"
    assert settings.api.port == 9000
    assert settings.app_name == settings.application.name
    assert settings.postgres_dsn.startswith("postgresql+asyncpg://")
    logger.debug("typed_settings_test_completed")


def test_feature_flags_are_typed() -> None:
    """Feature flags should expose enabled flag names."""
    settings = Settings(
        application={"environment": "testing"},
        feature_flags={"enable_gpu": True, "enable_hybrid_search": True},
    )
    assert "enable_gpu" in settings.feature_flags.enabled_flags()
    assert "enable_hybrid_search" in settings.feature_flags.enabled_flags()
    logger.debug("feature_flag_test_completed")


def test_environment_detection_rejects_unknown_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    """Environment detection should reject unsupported profiles."""
    monkeypatch.setenv("CONTEXTFORGE_ENVIRONMENT", "moonbase")
    with pytest.raises(UnsupportedEnvironment):
        detect_environment()
    logger.debug("environment_detection_test_completed")


def test_configuration_summary_masks_operational_shape() -> None:
    """The configuration summary should be human-readable and bounded."""
    settings = Settings(application={"environment": "testing"})
    rendered = configuration_summary(settings).render()
    assert "ContextForge Configuration" in rendered
    assert "Environment : Testing" in rendered
    logger.debug("configuration_summary_test_completed")


def test_validation_rejects_unsafe_production_debug() -> None:
    """Startup validation should reject debug mode in production."""
    settings = Settings(application={"environment": "production", "debug": True})
    with pytest.raises(ValidationFailure):
        validate_settings(settings)
    logger.debug("configuration_validation_test_completed")


def test_registry_caches_and_reloads(monkeypatch: pytest.MonkeyPatch) -> None:
    """The registry should cache settings and support reload."""
    monkeypatch.setenv("CONTEXTFORGE_ENVIRONMENT", "testing")
    registry = ConfigurationRegistry.instance()
    registry.clear()
    first = registry.get_settings()
    second = registry.get_settings()
    assert first is second
    reloaded = registry.reload()
    assert reloaded is not first
    registry.clear()
    logger.debug("configuration_registry_test_completed")


def test_config_utils_parse_and_mask_values() -> None:
    """Configuration utility helpers should parse common environment formats."""
    assert parse_bool("true") is True
    assert parse_duration_seconds("2m") == 120
    assert parse_byte_size("2mb") == 2 * 1024 * 1024
    assert mask_secret("abc") == "***"
    logger.debug("configuration_utils_test_completed")


def test_blank_optional_values_normalize_to_none() -> None:
    """Blank optional environment values should not break settings loading."""
    settings = Settings(
        application={"environment": "testing"},
        database={"dsn": "", "password": ""},
        security={"secret_key": "", "vault_url": ""},
        llm={"base_url": "", "api_key": ""},
        authentication={"jwks_url": ""},
        telemetry={"otlp_endpoint": ""},
    )
    assert settings.database.dsn is None
    assert settings.database.password is None
    assert settings.security.secret_key is None
    assert settings.llm.base_url is None
    assert settings.authentication.jwks_url is None
    assert settings.telemetry.otlp_endpoint is None
    logger.debug("blank_optional_values_test_completed")


def test_environment_names_include_future_kubernetes() -> None:
    """Supported environments should include the future Kubernetes profile."""
    assert EnvironmentName.KUBERNETES.value == "kubernetes"
    logger.debug("environment_constants_test_completed")
