"""Infrastructure tests for the FastAPI application."""

from __future__ import annotations

from fastapi.testclient import TestClient
import structlog

from app.config.settings import Settings
from app.core.application import create_application

logger = structlog.get_logger(__name__)


def test_root_endpoint_returns_service_metadata() -> None:
    """The root endpoint should expose service metadata."""
    app = create_application(_test_settings())
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["service"] == "ContextForge"
    assert payload["api_version"] == "v1"
    logger.debug("root_endpoint_test_completed")


def test_live_endpoint_returns_heartbeat() -> None:
    """The liveness endpoint should not depend on external services."""
    app = create_application(_test_settings())
    with TestClient(app) as client:
        response = client.get("/live")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    logger.debug("live_endpoint_test_completed")


def test_ready_endpoint_reports_unavailable_without_dependencies() -> None:
    """The readiness endpoint should report unavailable dependencies when absent."""
    settings = _test_settings(
        database={"dsn": "postgresql+asyncpg://bad:bad@127.0.0.1:1/bad"},
        redis={"url": "redis://127.0.0.1:1/0"},
        qdrant={"url": "http://127.0.0.1:1"},
        runtime={"health_timeout_seconds": 0.05},
    )
    app = create_application(settings)
    with TestClient(app) as client:
        response = client.get("/ready")
    assert response.status_code == 503
    payload = response.json()
    assert payload["success"] is False
    assert payload["components"]["postgres"]["status"] == "unavailable"
    logger.debug("ready_endpoint_test_completed")


def _test_settings(**overrides: object) -> Settings:
    """Create deterministic settings for infrastructure tests."""
    values = {
        "application": {"environment": "local", "debug": True},
        "logging": {"level": "WARNING"},
        "api": {
            "trusted_hosts": ["testserver", "localhost", "127.0.0.1"],
            "cors_origins": ["http://localhost:3000"],
            "docs_url": None,
            "redoc_url": None,
            "openapi_url": None,
        },
    }
    values.update(overrides)
    return Settings(**values)
