"""Redis client lifecycle management."""

from __future__ import annotations

import time
from dataclasses import dataclass

from redis.asyncio import Redis
import structlog

from app.config.settings import Settings
from app.schemas.health import ComponentHealth

logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class RedisClientManager:
    """Own the Redis client lifecycle."""

    settings: Settings
    client: Redis | None = None

    async def connect(self) -> None:
        """Initialize the Redis client."""
        if self.client is not None:
            logger.warning("redis_client_already_initialized")
            return
        self.client = Redis.from_url(self.settings.redis_url, decode_responses=True)
        logger.info("redis_client_initialized")

    async def close(self) -> None:
        """Close the Redis client."""
        if self.client is None:
            logger.info("redis_client_not_initialized")
            return
        await self.client.aclose()
        self.client = None
        logger.info("redis_client_closed")

    async def health(self) -> ComponentHealth:
        """Check Redis connectivity with PING."""
        if self.client is None:
            return ComponentHealth(status="unknown", details={"reason": "client_not_initialized"})
        started = time.perf_counter()
        try:
            await self.client.ping()
            latency_ms = (time.perf_counter() - started) * 1000
            return ComponentHealth(status="ok", latency_ms=round(latency_ms, 3))
        except Exception as exc:
            logger.warning("redis_health_check_failed", error=str(exc))
            latency_ms = (time.perf_counter() - started) * 1000
            return ComponentHealth(
                status="unavailable",
                latency_ms=round(latency_ms, 3),
                details={"error": exc.__class__.__name__},
            )
