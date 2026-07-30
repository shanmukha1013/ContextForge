"""Repository abstractions for ContextForge persistence."""

from __future__ import annotations

import structlog

from app.repositories.base import Repository
from app.repositories.generic import GenericRepository
from app.repositories.unit_of_work import UnitOfWork

logger = structlog.get_logger(__name__)

__all__ = ["GenericRepository", "Repository", "UnitOfWork", "logger"]
