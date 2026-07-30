"""Exception safety middleware."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.responses import ORJSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import structlog

from app.logging.context import get_request_id
from app.schemas.error import ErrorBody, ErrorResponse

logger = structlog.get_logger(__name__)


class ExceptionSafetyMiddleware(BaseHTTPMiddleware):
    """Return standardized errors for unexpected middleware-layer failures."""

    async def dispatch(self, request: Request, call_next: Callable[..., object]) -> Response:
        """Catch uncaught exceptions outside route exception handlers."""
        try:
            return await call_next(request)
        except Exception as exc:
            logger.exception("middleware_unhandled_error", path=request.url.path, error=str(exc))
            payload = ErrorResponse(
                error=ErrorBody(
                    code="INTERNAL_SERVER_ERROR",
                    message="An unexpected error occurred",
                    details={"request_id": get_request_id()},
                )
            )
            return ORJSONResponse(status_code=500, content=payload.model_dump())
