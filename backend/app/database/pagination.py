"""Reusable pagination primitives for repository queries."""

from __future__ import annotations

from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator
import structlog

logger = structlog.get_logger(__name__)

T = TypeVar("T")
SortDirection = Literal["asc", "desc"]


class SortSpec(BaseModel):
    """A validated sort expression."""

    model_config = ConfigDict(extra="forbid")

    field: str = Field(min_length=1, max_length=128)
    direction: SortDirection = "asc"

    @field_validator("field")
    @classmethod
    def validate_field(cls, value: str) -> str:
        """Prevent unsafe sort field names."""
        if not value.replace("_", "").isalnum():
            raise ValueError("sort field must be alphanumeric or underscore")
        return value


class LimitOffsetPage(BaseModel, Generic[T]):
    """Limit-offset paginated response."""

    model_config = ConfigDict(extra="forbid")

    items: list[T]
    total: int = Field(ge=0)
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)
    has_next: bool


class CursorPage(BaseModel, Generic[T]):
    """Cursor paginated response."""

    model_config = ConfigDict(extra="forbid")

    items: list[T]
    next_cursor: str | None = None
    limit: int = Field(ge=1)
    has_next: bool


class PaginationParams(BaseModel):
    """Validated pagination request parameters."""

    model_config = ConfigDict(extra="forbid")

    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)
    sort: list[SortSpec] = Field(default_factory=list)


logger.debug("pagination_models_loaded")
