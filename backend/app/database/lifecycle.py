"""Database lifecycle orchestration."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
import structlog

from app.config.settings import Settings
from app.database.engine import DatabaseEngineManager
from app.database.session import create_session_factory

logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class DatabaseLifecycle:
    """Coordinate database engine and session factory lifecycle."""

    settings: Settings
    engine_manager: DatabaseEngineManager
    session_factory: async_sessionmaker[AsyncSession] | None = None

    @classmethod
    def create(cls, settings: Settings) -> "DatabaseLifecycle":
        """Create a lifecycle manager from settings."""
        return cls(settings=settings, engine_manager=DatabaseEngineManager(settings=settings))

    async def start(self) -> None:
        """Start database infrastructure."""
        await self.engine_manager.connect()
        if self.engine_manager.engine is None:
            raise RuntimeError("database engine was not initialized")
        self.session_factory = create_session_factory(self.engine_manager.engine)
        logger.info("database_lifecycle_started")

    async def stop(self) -> None:
        """Stop database infrastructure."""
        await self.engine_manager.close()
        self.session_factory = None
        logger.info("database_lifecycle_stopped")
