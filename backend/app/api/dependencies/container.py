"""Dependency injection container for infrastructure services."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
import structlog

from app.cache.client import RedisClientManager
from app.config.settings import Settings
from app.database.engine import DatabaseEngineManager
from app.vectorstore.client import QdrantClientManager

logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class AppContainer:
    """Application-wide infrastructure dependency container."""

    settings: Settings
    database: DatabaseEngineManager
    session_factory: async_sessionmaker[AsyncSession] | None
    cache: RedisClientManager
    vectorstore: QdrantClientManager


def get_container(request: Request) -> AppContainer:
    """Return the application dependency container."""
    container = request.app.state.container
    logger.debug("container_requested")
    return container


def get_settings(request: Request) -> Settings:
    """Return application settings from the container."""
    container: AppContainer = request.app.state.container
    logger.debug("settings_dependency_requested")
    return container.settings
