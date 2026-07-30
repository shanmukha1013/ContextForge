"""Enterprise ORM base model with audit, soft delete, and optimistic locking."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, declared_attr, mapped_column
import structlog

from app.database.base import Base

logger = structlog.get_logger(__name__)


def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(UTC)


class BaseModel(Base):
    """Base ORM model for all persisted ContextForge entities."""

    __abstract__ = True

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
        index=True,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    updated_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)

    __mapper_args__ = {"version_id_col": version}

    @declared_attr.directive
    def __tablename__(cls) -> str:
        """Generate a snake_case table name from the class name."""
        return _camel_to_snake(cls.__name__)

    def soft_delete(self, actor: str | None = None) -> None:
        """Mark the entity as deleted without removing its row."""
        self.is_deleted = True
        self.deleted_at = utc_now()
        self.updated_by = actor
        logger.debug("entity_soft_deleted", model=self.__class__.__name__, id=str(self.id))

    def restore(self, actor: str | None = None) -> None:
        """Restore a previously soft-deleted entity."""
        self.is_deleted = False
        self.deleted_at = None
        self.updated_by = actor
        logger.debug("entity_restored", model=self.__class__.__name__, id=str(self.id))

    def update_audit(self, actor: str | None = None) -> None:
        """Update audit fields for a write operation."""
        self.updated_by = actor
        self.updated_at = utc_now()

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of mapped scalar fields."""
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}


def _camel_to_snake(value: str) -> str:
    """Convert a CamelCase model name to snake_case."""
    output = []
    for index, char in enumerate(value):
        if char.isupper() and index > 0:
            output.append("_")
        output.append(char.lower())
    return "".join(output)
