"""Service package reserved for future application services."""

from __future__ import annotations

import structlog

logger = structlog.get_logger(__name__)

__all__ = ["logger"]
