"""Reusable transaction manager for SQLAlchemy async sessions."""

from __future__ import annotations

from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.database.exceptions import TransactionError

logger = structlog.get_logger(__name__)


class TransactionManager:
    """Manage commit, rollback, and nested transactions for one session."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize the transaction manager."""
        self.session = session

    async def __aenter__(self) -> "TransactionManager":
        """Enter a transaction context."""
        if not self.session.in_transaction():
            await self.session.begin()
        logger.debug("transaction_started")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Commit on success and rollback on failure."""
        if exc is not None:
            await self.rollback()
            logger.warning("transaction_rolled_back", error=str(exc))
            return
        await self.commit()

    async def commit(self) -> None:
        """Commit the active transaction."""
        try:
            await self.session.commit()
            logger.debug("transaction_committed")
        except Exception as exc:
            logger.exception("transaction_commit_failed", error=str(exc))
            raise TransactionError("failed to commit transaction", {"error": str(exc)}) from exc

    async def rollback(self) -> None:
        """Rollback the active transaction."""
        try:
            await self.session.rollback()
            logger.debug("transaction_rollback_completed")
        except Exception as exc:
            logger.exception("transaction_rollback_failed", error=str(exc))
            raise TransactionError("failed to rollback transaction", {"error": str(exc)}) from exc

    async def savepoint(self) -> object:
        """Create a nested transaction savepoint."""
        logger.debug("transaction_savepoint_created")
        return await self.session.begin_nested()
