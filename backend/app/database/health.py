"""Database health check service."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncEngine
import structlog

from app.config.settings import Settings
from app.database.engine import DatabaseEngineManager
from app.schemas.health import ComponentHealth

logger = structlog.get_logger(__name__)


class DatabaseHealthCheck:
    """Reusable database health checker."""

    def __init__(self, settings: Settings, engine: AsyncEngine | None) -> None:
        """Initialize the health checker."""
        self._manager = DatabaseEngineManager(settings=settings, engine=engine)

    async def check(self) -> ComponentHealth:
        """Return database health status."""
        health = await self._manager.health()
        logger.debug("database_health_checked", status=health.status)
        return health
