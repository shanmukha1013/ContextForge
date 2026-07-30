"""HTTP request logging middleware."""

from __future__ import annotations

from collections.abc import Callable
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import structlog

from app.logging.context import get_request_id

logger = structlog.get_logger(__name__)


class AccessLogMiddleware(BaseHTTPMiddleware):
    """Log one structured event for every HTTP request."""

    async def dispatch(self, request: Request, call_next: Callable[..., object]) -> Response:
        """Log request start and completion metadata."""
        started = time.perf_counter()
        logger.info("request_started", method=request.method, path=request.url.path)
        response = await call_next(request)
        latency_ms = (time.perf_counter() - started) * 1000
        logger.info(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            latency_ms=round(latency_ms, 3),
            request_id=get_request_id(),
        )
        return response
