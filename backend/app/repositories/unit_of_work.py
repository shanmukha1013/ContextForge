"""Unit of Work implementation for transactional repository coordination."""

from __future__ import annotations

from types import TracebackType
from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
import structlog

from app.database.exceptions import TransactionError
from app.database.transaction import TransactionManager
from app.models.base_model import BaseModel
from app.repositories.generic import GenericRepository

logger = structlog.get_logger(__name__)

ModelT = TypeVar("ModelT", bound=BaseModel)


class UnitOfWork:
    """Coordinate repositories within a single database transaction."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        """Initialize the unit of work."""
        self._session_factory = session_factory
        self.session: AsyncSession | None = None
        self.transaction: TransactionManager | None = None

    async def __aenter__(self) -> "UnitOfWork":
        """Open a session and begin a transaction."""
        self.session = self._session_factory()
        self.transaction = TransactionManager(self.session)
        await self.transaction.__aenter__()
        logger.debug("unit_of_work_started")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Commit or rollback and close the session."""
        if self.transaction is None or self.session is None:
            raise TransactionError("unit of work was not initialized")
        await self.transaction.__aexit__(exc_type, exc, traceback)
        await self.session.close()
        logger.debug("unit_of_work_closed")

    def repository(self, model: type[ModelT]) -> GenericRepository[ModelT]:
        """Return a repository for a model bound to this unit of work."""
        if self.session is None:
            raise TransactionError("unit of work session is not initialized")
        return GenericRepository(session=self.session, model=model)

    async def commit(self) -> None:
        """Commit the active transaction."""
        if self.transaction is None:
            raise TransactionError("unit of work transaction is not initialized")
        await self.transaction.commit()

    async def rollback(self) -> None:
        """Rollback the active transaction."""
        if self.transaction is None:
            raise TransactionError("unit of work transaction is not initialized")
        await self.transaction.rollback()

    async def savepoint(self) -> object:
        """Create a nested savepoint."""
        if self.transaction is None:
            raise TransactionError("unit of work transaction is not initialized")
        return await self.transaction.savepoint()
