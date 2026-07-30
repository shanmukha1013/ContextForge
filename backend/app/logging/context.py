"""Request-scoped logging context helpers."""

from __future__ import annotations

from contextvars import ContextVar
from uuid import uuid4

import structlog

logger = structlog.get_logger(__name__)

request_id_context: ContextVar[str | None] = ContextVar("request_id", default=None)


def generate_request_id() -> str:
    """Generate an opaque request correlation identifier."""
    request_id = uuid4().hex
    logger.debug("request_id_generated", request_id=request_id)
    return request_id


def set_request_id(request_id: str) -> None:
    """Set the current request identifier."""
    request_id_context.set(request_id)
    structlog.contextvars.bind_contextvars(request_id=request_id)


def get_request_id() -> str | None:
    """Return the current request identifier."""
    return request_id_context.get()


def clear_request_context() -> None:
    """Clear request-scoped logging context."""
    structlog.contextvars.clear_contextvars()
    request_id_context.set(None)
