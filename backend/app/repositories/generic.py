"""Generic SQLAlchemy repository implementation."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import delete as sqlalchemy_delete
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError
import structlog

from app.database.exceptions import DuplicateEntity, EntityNotFound, OptimisticLockError, RepositoryError
from app.database.pagination import LimitOffsetPage, PaginationParams
from app.database.query import apply_filters, apply_search, apply_sorting, base_select
from app.models.base_model import BaseModel
from app.repositories.base import Repository

logger = structlog.get_logger(__name__)

ModelT = TypeVar("ModelT", bound=BaseModel)


class GenericRepository(Repository[ModelT], Generic[ModelT]):
    """Reusable SQLAlchemy repository for BaseModel entities."""

    def __init__(self, session: AsyncSession, model: type[ModelT]) -> None:
        """Initialize the repository."""
        self.session = session
        self.model = model

    async def create(self, entity: ModelT) -> ModelT:
        """Persist a new entity."""
        try:
            self.session.add(entity)
            await self.session.flush()
            logger.debug("entity_created", model=self.model.__name__, id=str(entity.id))
            return entity
        except IntegrityError as exc:
            logger.warning("duplicate_entity", model=self.model.__name__, error=str(exc))
            raise DuplicateEntity("entity violates a uniqueness constraint") from exc
        except Exception as exc:
            raise RepositoryError("failed to create entity", {"model": self.model.__name__}) from exc

    async def bulk_create(self, entities: Iterable[ModelT]) -> list[ModelT]:
        """Persist many entities."""
        items = list(entities)
        self.session.add_all(items)
        await self.session.flush()
        logger.debug("entities_bulk_created", model=self.model.__name__, count=len(items))
        return items

    async def update(self, entity: ModelT, actor: str | None = None) -> ModelT:
        """Persist changes to an entity."""
        try:
            entity.update_audit(actor)
            merged = await self.session.merge(entity)
            await self.session.flush()
            logger.debug("entity_updated", model=self.model.__name__, id=str(merged.id))
            return merged
        except StaleDataError as exc:
            raise OptimisticLockError("entity was modified by another transaction") from exc
        except Exception as exc:
            raise RepositoryError("failed to update entity", {"model": self.model.__name__}) from exc

    async def bulk_update(self, entities: Iterable[ModelT], actor: str | None = None) -> list[ModelT]:
        """Update many entities."""
        updated = []
        for entity in entities:
            updated.append(await self.update(entity, actor))
        return updated

    async def get(self, entity_id: UUID, include_deleted: bool = False) -> ModelT | None:
        """Return an entity by identifier."""
        statement = base_select(self.model, include_deleted).where(self.model.id == entity_id)
        result = await self.session.scalar(statement)
        logger.debug("entity_get_completed", model=self.model.__name__, found=result is not None)
        return result

    async def get_or_raise(self, entity_id: UUID, include_deleted: bool = False) -> ModelT:
        """Return an entity or raise EntityNotFound."""
        entity = await self.get(entity_id, include_deleted)
        if entity is None:
            raise EntityNotFound("entity not found", {"model": self.model.__name__, "id": str(entity_id)})
        return entity

    async def list(
        self,
        *,
        limit: int = 100,
        offset: int = 0,
        include_deleted: bool = False,
    ) -> list[ModelT]:
        """List entities using limit-offset pagination."""
        statement = base_select(self.model, include_deleted).limit(limit).offset(offset)
        results = list((await self.session.scalars(statement)).all())
        logger.debug("entities_listed", model=self.model.__name__, count=len(results))
        return results

    async def exists(self, entity_id: UUID, include_deleted: bool = False) -> bool:
        """Return whether an entity exists."""
        statement = base_select(self.model, include_deleted).where(self.model.id == entity_id).limit(1)
        exists = (await self.session.scalar(statement)) is not None
        logger.debug("entity_exists_checked", model=self.model.__name__, exists=exists)
        return exists

    async def count(self, filters: dict[str, Any] | None = None, include_deleted: bool = False) -> int:
        """Count entities matching optional filters."""
        statement = select(func.count()).select_from(self.model)
        if not include_deleted:
            statement = statement.where(self.model.is_deleted.is_(False))
        if filters:
            statement = apply_filters(statement, self.model, filters)
        value = int(await self.session.scalar(statement) or 0)
        logger.debug("entities_counted", model=self.model.__name__, count=value)
        return value

    async def filter(
        self,
        filters: dict[str, Any],
        *,
        limit: int = 100,
        offset: int = 0,
        include_deleted: bool = False,
    ) -> list[ModelT]:
        """Return entities matching equality filters."""
        statement = apply_filters(base_select(self.model, include_deleted), self.model, filters)
        statement = statement.limit(limit).offset(offset)
        return list((await self.session.scalars(statement)).all())

    async def search(
        self,
        search: str,
        fields: list[str],
        *,
        limit: int = 100,
        include_deleted: bool = False,
    ) -> list[ModelT]:
        """Search text fields with case-insensitive matching."""
        statement = apply_search(base_select(self.model, include_deleted), self.model, search, fields)
        statement = statement.limit(limit)
        return list((await self.session.scalars(statement)).all())

    async def paginate(
        self,
        params: PaginationParams,
        filters: dict[str, Any] | None = None,
        include_deleted: bool = False,
    ) -> LimitOffsetPage[ModelT]:
        """Return a limit-offset paginated page."""
        statement = base_select(self.model, include_deleted)
        if filters:
            statement = apply_filters(statement, self.model, filters)
        statement = apply_sorting(statement, self.model, params.sort)
        total = await self.count(filters=filters, include_deleted=include_deleted)
        items = list((await self.session.scalars(statement.limit(params.limit).offset(params.offset))).all())
        return LimitOffsetPage(
            items=items,
            total=total,
            limit=params.limit,
            offset=params.offset,
            has_next=params.offset + len(items) < total,
        )

    async def delete(self, entity: ModelT) -> None:
        """Physically delete an entity."""
        await self.session.delete(entity)
        await self.session.flush()
        logger.debug("entity_deleted", model=self.model.__name__, id=str(entity.id))

    async def force_delete(self, entity_id: UUID) -> None:
        """Physically delete an entity by identifier."""
        await self.session.execute(sqlalchemy_delete(self.model).where(self.model.id == entity_id))
        await self.session.flush()
        logger.debug("entity_force_deleted", model=self.model.__name__, id=str(entity_id))

    async def soft_delete(self, entity: ModelT, actor: str | None = None) -> ModelT:
        """Soft delete an entity."""
        entity.soft_delete(actor)
        await self.session.flush()
        logger.debug("entity_soft_deleted_repository", model=self.model.__name__, id=str(entity.id))
        return entity

    async def restore(self, entity: ModelT, actor: str | None = None) -> ModelT:
        """Restore a soft-deleted entity."""
        entity.restore(actor)
        await self.session.flush()
        logger.debug("entity_restored_repository", model=self.model.__name__, id=str(entity.id))
        return entity

    async def bulk_delete(self, entities: Iterable[ModelT]) -> None:
        """Physically delete many entities."""
        for entity in entities:
            await self.session.delete(entity)
        await self.session.flush()
        logger.debug("entities_bulk_deleted", model=self.model.__name__)
