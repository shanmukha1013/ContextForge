"""Infrastructure health service."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable

import structlog

from app.api.dependencies.container import AppContainer
from app.schemas.health import ComponentHealth, HealthResponse

logger = structlog.get_logger(__name__)


class HealthService:
    """Coordinate health checks across infrastructure dependencies."""

    def __init__(self, container: AppContainer) -> None:
        """Initialize the health service."""
        self._container = container

    async def health(self) -> HealthResponse:
        """Return component state without forcing dependency checks."""
        components = {
            "application": ComponentHealth(status="ok"),
            "postgres": _initialized(self._container.database.engine is not None),
            "redis": _initialized(self._container.cache.client is not None),
            "qdrant": _initialized(self._container.vectorstore.client is not None),
        }
        response = self._build_response(components)
        logger.debug("health_response_created", status=response.status)
        return response

    async def ready(self) -> HealthResponse:
        """Return readiness by checking all required dependencies."""
        timeout = self._container.settings.health_timeout_seconds
        postgres, redis, qdrant = await asyncio.gather(
            _with_timeout(self._container.database.health(), timeout),
            _with_timeout(self._container.cache.health(), timeout),
            _with_timeout(self._container.vectorstore.health(), timeout),
        )
        components = {
            "postgres": postgres,
            "redis": redis,
            "qdrant": qdrant,
        }
        response = self._build_response(components)
        logger.debug("readiness_response_created", status=response.status)
        return response

    def _build_response(self, components: dict[str, ComponentHealth]) -> HealthResponse:
        """Build a health response with aggregate status."""
        status = "ok" if all(item.status == "ok" for item in components.values()) else "degraded"
        if any(item.status == "unavailable" for item in components.values()):
            status = "unavailable"
        settings = self._container.settings
        return HealthResponse(
            success=status == "ok",
            status=status,
            service=settings.app_name,
            environment=settings.environment,
            components=components,
        )


def _initialized(value: bool) -> ComponentHealth:
    """Return a component status based on initialization state."""
    if value:
        return ComponentHealth(status="ok")
    return ComponentHealth(status="unknown", details={"reason": "not_initialized"})


async def _with_timeout(check: Awaitable[ComponentHealth], timeout: float) -> ComponentHealth:
    """Run a component health check with a timeout."""
    try:
        return await asyncio.wait_for(check, timeout=timeout)
    except TimeoutError:
        logger.warning("component_health_check_timed_out", timeout=timeout)
        return ComponentHealth(status="unavailable", details={"error": "timeout"})
