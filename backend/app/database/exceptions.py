"""Database and persistence exception types."""

from __future__ import annotations

from typing import Any

import structlog

logger = structlog.get_logger(__name__)


class DatabaseError(Exception):
    """Base exception for persistence failures."""

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        """Initialize a database exception."""
        super().__init__(message)
        self.message = message
        self.details = details or {}
        logger.debug("database_error_created", message=message, details=self.details)


class DatabaseConnectionError(DatabaseError):
    """Raised when the database cannot be reached."""


class TransactionError(DatabaseError):
    """Raised when transaction management fails."""


class RepositoryError(DatabaseError):
    """Raised when repository operations fail."""


class OptimisticLockError(DatabaseError):
    """Raised when optimistic locking detects a stale update."""


class EntityNotFound(DatabaseError):
    """Raised when an entity cannot be found."""


class DuplicateEntity(DatabaseError):
    """Raised when a uniqueness conflict occurs."""


class MigrationError(DatabaseError):
    """Raised when migrations fail."""
