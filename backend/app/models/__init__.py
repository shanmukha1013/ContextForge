"""ORM model package for ContextForge persistence."""

from __future__ import annotations

import structlog

from app.models.base_model import BaseModel

logger = structlog.get_logger(__name__)

__all__ = ["BaseModel", "logger"]
