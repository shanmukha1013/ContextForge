"""Request ID middleware for correlation and traceability."""

from __future__ import annotations

from collections.abc import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import structlog

from app.config.settings import Settings
from app.logging.context import clear_request_context, generate_request_id, set_request_id

logger = structlog.get_logger(__name__)


class RequestIdMiddleware(BaseHTTPMiddleware):
    """Attach a request ID to every request and response."""

    def __init__(self, app: object, settings: Settings) -> None:
        """Initialize request ID middleware."""
        super().__init__(app)
        self._settings = settings

    async def dispatch(self, request: Request, call_next: Callable[..., object]) -> Response:
        """Bind request ID context for the request lifetime."""
        request_id = request.headers.get(self._settings.request_id_header) or generate_request_id()
        set_request_id(request_id)
        try:
            response = await call_next(request)
            response.headers[self._settings.request_id_header] = request_id
            return response
        finally:
            clear_request_context()
            logger.debug("request_context_cleared", request_id=request_id)
