"""Processing time middleware."""

from __future__ import annotations

from collections.abc import Callable
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import structlog

from app.config.settings import Settings

logger = structlog.get_logger(__name__)


class ProcessingTimeMiddleware(BaseHTTPMiddleware):
    """Add request processing time to response headers."""

    def __init__(self, app: object, settings: Settings) -> None:
        """Initialize processing time middleware."""
        super().__init__(app)
        self._settings = settings

    async def dispatch(self, request: Request, call_next: Callable[..., object]) -> Response:
        """Measure elapsed processing time."""
        started = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - started) * 1000
        response.headers[self._settings.process_time_header] = f"{elapsed_ms:.3f}"
        logger.debug("processing_time_recorded", elapsed_ms=round(elapsed_ms, 3))
        return response
