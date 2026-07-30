"""FastAPI dependencies for database sessions and transactions."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
import structlog

from app.api.dependencies.container import AppContainer, get_container
from app.database.exceptions import DatabaseConnectionError
from app.database.session import session_scope
from app.database.transaction import TransactionManager
from app.repositories.generic import GenericRepository

logger = structlog.get_logger(__name__)


def get_session_factory(container: AppContainer = Depends(get_container)) -> async_sessionmaker[AsyncSession]:
    """Return the application session factory."""
    if container.session_factory is None:
        raise DatabaseConnectionError("database session factory is not initialized")
    return container.session_factory


async def get_session(
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
) -> AsyncIterator[AsyncSession]:
    """Yield an async session for FastAPI routes."""
    async for session in session_scope(session_factory):
        yield session


async def get_transaction(session: AsyncSession = Depends(get_session)) -> TransactionManager:
    """Return a transaction manager for the current request session."""
    logger.debug("transaction_dependency_requested")
    return TransactionManager(session)


def get_repository(model: type[Any]) -> Any:
    """Create a typed repository dependency for a model class."""

    def dependency(session: AsyncSession = Depends(get_session)) -> GenericRepository[Any]:
        """Return a generic repository bound to the request session."""
        return GenericRepository(session=session, model=model)

    return dependency
