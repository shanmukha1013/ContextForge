"""Application lifespan management."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
import structlog

from app.api.dependencies.container import AppContainer
from app.cache.client import RedisClientManager
from app.config.settings import Settings
from app.database.lifecycle import DatabaseLifecycle
from app.vectorstore.client import QdrantClientManager

logger = structlog.get_logger(__name__)


def create_lifespan(settings: Settings) -> object:
    """Create a FastAPI lifespan context manager."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        """Initialize and close infrastructure dependencies."""
        logger.info("application_startup_started", service=settings.app_name)
        database_lifecycle = DatabaseLifecycle.create(settings)
        cache = RedisClientManager(settings=settings)
        vectorstore = QdrantClientManager(settings=settings)

        await database_lifecycle.start()
        await cache.connect()
        await vectorstore.connect()

        app.state.container = AppContainer(
            settings=settings,
            database=database_lifecycle.engine_manager,
            session_factory=database_lifecycle.session_factory,
            cache=cache,
            vectorstore=vectorstore,
        )
        logger.info("application_startup_completed", service=settings.app_name)
        try:
            yield
        finally:
            logger.info("application_shutdown_started", service=settings.app_name)
            await vectorstore.close()
            await cache.close()
            await database_lifecycle.stop()
            logger.info("application_shutdown_completed", service=settings.app_name)

    return lifespan
