"""Qdrant HTTP client lifecycle management."""

from __future__ import annotations

import time
from dataclasses import dataclass

import httpx
import structlog

from app.config.settings import Settings
from app.schemas.health import ComponentHealth

logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class QdrantClientManager:
    """Own Qdrant HTTP client lifecycle for infrastructure checks."""

    settings: Settings
    client: httpx.AsyncClient | None = None

    async def connect(self) -> None:
        """Initialize the Qdrant HTTP client."""
        if self.client is not None:
            logger.warning("qdrant_client_already_initialized")
            return
        timeout = httpx.Timeout(self.settings.health_timeout_seconds)
        self.client = httpx.AsyncClient(base_url=self.settings.qdrant_url, timeout=timeout)
        logger.info("qdrant_client_initialized", base_url=self.settings.qdrant_url)

    async def close(self) -> None:
        """Close the Qdrant HTTP client."""
        if self.client is None:
            logger.info("qdrant_client_not_initialized")
            return
        await self.client.aclose()
        self.client = None
        logger.info("qdrant_client_closed")

    async def health(self) -> ComponentHealth:
        """Check Qdrant readiness through its HTTP API."""
        if self.client is None:
            return ComponentHealth(status="unknown", details={"reason": "client_not_initialized"})
        started = time.perf_counter()
        try:
            response = await self.client.get("/readyz")
            response.raise_for_status()
            latency_ms = (time.perf_counter() - started) * 1000
            return ComponentHealth(status="ok", latency_ms=round(latency_ms, 3))
        except Exception as exc:
            logger.warning("qdrant_health_check_failed", error=str(exc))
            latency_ms = (time.perf_counter() - started) * 1000
            return ComponentHealth(
                status="unavailable",
                latency_ms=round(latency_ms, 3),
                details={"error": exc.__class__.__name__},
            )
