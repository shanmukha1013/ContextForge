"""Repository interface definitions."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar
from uuid import UUID

import structlog

from app.database.pagination import LimitOffsetPage, PaginationParams
from app.models.base_model import BaseModel

logger = structlog.get_logger(__name__)

ModelT = TypeVar("ModelT", bound=BaseModel)


class Repository(ABC, Generic[ModelT]):
    """Abstract repository contract for persisted entities."""

    @abstractmethod
    async def create(self, entity: ModelT) -> ModelT:
        """Persist a new entity."""

    @abstractmethod
    async def update(self, entity: ModelT, actor: str | None = None) -> ModelT:
        """Persist changes to an entity."""

    @abstractmethod
    async def get(self, entity_id: UUID, include_deleted: bool = False) -> ModelT | None:
        """Return an entity by identifier."""

    @abstractmethod
    async def delete(self, entity: ModelT) -> None:
        """Physically delete an entity."""

    @abstractmethod
    async def soft_delete(self, entity: ModelT, actor: str | None = None) -> ModelT:
        """Soft delete an entity."""

    @abstractmethod
    async def restore(self, entity: ModelT, actor: str | None = None) -> ModelT:
        """Restore a soft-deleted entity."""

    @abstractmethod
    async def paginate(self, params: PaginationParams) -> LimitOffsetPage[ModelT]:
        """Return a paginated result set."""
