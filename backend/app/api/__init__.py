"""API package containing routers, dependencies, and middleware."""

from __future__ import annotations

import structlog

logger = structlog.get_logger(__name__)

__all__ = ["logger"]
