"""Shared SQLAlchemy metadata for ContextForge persistence."""

from __future__ import annotations

from sqlalchemy import MetaData
import structlog

from app.database.naming import NAMING_CONVENTION

logger = structlog.get_logger(__name__)

metadata = MetaData(naming_convention=NAMING_CONVENTION)

logger.debug("database_metadata_initialized")
