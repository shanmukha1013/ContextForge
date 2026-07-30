"""Global FastAPI exception handlers."""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import ORJSONResponse
import structlog

from app.exceptions.errors import ContextForgeError
from app.logging.context import get_request_id
from app.schemas.error import ErrorBody, ErrorResponse

logger = structlog.get_logger(__name__)


async def contextforge_error_handler(request: Request, exc: ContextForgeError) -> ORJSONResponse:
    """Handle expected ContextForge errors."""
    logger.warning("contextforge_error", path=request.url.path, code=exc.code)
    return _error_response(
        status_code=503,
        code=exc.code,
        message=exc.message,
        details=exc.details,
    )


async def http_error_handler(request: Request, exc: HTTPException) -> ORJSONResponse:
    """Handle FastAPI HTTP exceptions."""
    logger.warning("http_error", path=request.url.path, status_code=exc.status_code)
    return _error_response(
        status_code=exc.status_code,
        code="HTTP_ERROR",
        message=str(exc.detail),
        details={"request_id": get_request_id()},
    )


async def validation_error_handler(request: Request, exc: RequestValidationError) -> ORJSONResponse:
    """Handle request validation failures."""
    logger.warning("validation_error", path=request.url.path)
    return _error_response(
        status_code=422,
        code="VALIDATION_ERROR",
        message="Request validation failed",
        details={"errors": exc.errors(), "request_id": get_request_id()},
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> ORJSONResponse:
    """Handle unexpected exceptions without leaking internals."""
    logger.exception("unhandled_error", path=request.url.path, error=str(exc))
    return _error_response(
        status_code=500,
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred",
        details={"request_id": get_request_id()},
    )


def _error_response(
    status_code: int,
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> ORJSONResponse:
    """Build a standardized error response."""
    payload = ErrorResponse(
        error=ErrorBody(code=code, message=message, details=details or {}),
    )
    return ORJSONResponse(status_code=status_code, content=payload.model_dump())
