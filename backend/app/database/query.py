"""Reusable query construction helpers."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, and_, asc, desc, or_, select
from sqlalchemy.orm import InstrumentedAttribute
import structlog

from app.database.pagination import SortSpec

logger = structlog.get_logger(__name__)


def base_select(model: type[Any], include_deleted: bool = False) -> Select[tuple[Any]]:
    """Build a select statement that excludes soft-deleted rows by default."""
    statement = select(model)
    if not include_deleted and hasattr(model, "is_deleted"):
        statement = statement.where(model.is_deleted.is_(False))
    logger.debug("base_select_created", model=model.__name__, include_deleted=include_deleted)
    return statement


def apply_filters(statement: Select[tuple[Any]], model: type[Any], filters: dict[str, Any]) -> Select[tuple[Any]]:
    """Apply equality filters to a statement."""
    conditions = []
    for field, value in filters.items():
        column = _column(model, field)
        if isinstance(value, list | tuple | set):
            conditions.append(column.in_(list(value)))
        elif value is None:
            conditions.append(column.is_(None))
        else:
            conditions.append(column == value)
    if conditions:
        statement = statement.where(and_(*conditions))
    logger.debug("filters_applied", model=model.__name__, fields=list(filters))
    return statement


def apply_search(
    statement: Select[tuple[Any]],
    model: type[Any],
    search: str | None,
    fields: list[str],
) -> Select[tuple[Any]]:
    """Apply a simple case-insensitive text search across selected fields."""
    if not search:
        return statement
    pattern = f"%{search}%"
    conditions = [_column(model, field).ilike(pattern) for field in fields]
    if conditions:
        statement = statement.where(or_(*conditions))
    logger.debug("search_applied", model=model.__name__, fields=fields)
    return statement


def apply_sorting(statement: Select[tuple[Any]], model: type[Any], sort: list[SortSpec]) -> Select[tuple[Any]]:
    """Apply validated sorting expressions to a statement."""
    for spec in sort:
        column = _column(model, spec.field)
        statement = statement.order_by(desc(column) if spec.direction == "desc" else asc(column))
    logger.debug("sorting_applied", model=model.__name__, sort=[item.model_dump() for item in sort])
    return statement


def _column(model: type[Any], field: str) -> InstrumentedAttribute[Any]:
    """Return a mapped model column or raise a clear error."""
    column = getattr(model, field, None)
    if column is None:
        raise ValueError(f"unknown model field: {field}")
    return column
