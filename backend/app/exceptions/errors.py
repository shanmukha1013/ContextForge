"""Application exception types for infrastructure-level failures."""

from __future__ import annotations

from typing import Any

import structlog

logger = structlog.get_logger(__name__)


class ContextForgeError(Exception):
    """Base class for expected ContextForge infrastructure errors."""

    def __init__(self, code: str, message: str, details: dict[str, Any] | None = None) -> None:
        """Initialize an expected application error."""
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}
        logger.debug("contextforge_error_created", code=code)


class InfrastructureUnavailableError(ContextForgeError):
    """Raised when an infrastructure dependency is unavailable."""

    def __init__(self, component: str, details: dict[str, Any] | None = None) -> None:
        """Initialize an infrastructure availability error."""
        super().__init__(
            code="INFRASTRUCTURE_UNAVAILABLE",
            message=f"{component} is unavailable",
            details=details,
        )
