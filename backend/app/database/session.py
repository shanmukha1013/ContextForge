"""Async database session factory and scoped session helpers."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextvars import ContextVar

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
import structlog

from app.database.exceptions import TransactionError

logger = structlog.get_logger(__name__)

current_session: ContextVar[AsyncSession | None] = ContextVar("current_database_session", default=None)


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Create an async SQLAlchemy session factory."""
    logger.info("database_session_factory_created")
    return async_sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)


async def session_scope(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    commit_on_success: bool = True,
) -> AsyncIterator[AsyncSession]:
    """Yield a session and clean it up with commit/rollback semantics."""
    async with session_factory() as session:
        token = current_session.set(session)
        try:
            yield session
            if commit_on_success:
                await session.commit()
                logger.debug("database_session_committed")
        except Exception as exc:
            await session.rollback()
            logger.warning("database_session_rolled_back", error=str(exc))
            raise
        finally:
            current_session.reset(token)
            await session.close()
            logger.debug("database_session_closed")


async def commit_or_raise(session: AsyncSession) -> None:
    """Commit a session and convert failures to transaction errors."""
    try:
        await session.commit()
        logger.debug("database_session_commit_completed")
    except Exception as exc:
        await session.rollback()
        logger.exception("database_session_commit_failed", error=str(exc))
        raise TransactionError("failed to commit session", {"error": str(exc)}) from exc
