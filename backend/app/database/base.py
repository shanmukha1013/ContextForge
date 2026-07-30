"""SQLAlchemy declarative base for ContextForge ORM models."""

from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase
import structlog

from app.database.metadata import metadata

logger = structlog.get_logger(__name__)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""

    metadata = metadata


logger.info("database_base_initialized")
