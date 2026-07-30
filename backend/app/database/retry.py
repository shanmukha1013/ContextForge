"""Async database retry policy with exponential backoff."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
import asyncio
from functools import wraps
from typing import ParamSpec, TypeVar

from sqlalchemy.exc import DBAPIError, OperationalError, TimeoutError
import structlog

logger = structlog.get_logger(__name__)

P = ParamSpec("P")
R = TypeVar("R")

RETRYABLE_SQLSTATE_PREFIXES = ("40",)
RETRYABLE_SQLSTATES = {"55P03", "57014"}


def is_retryable_database_error(exc: BaseException) -> bool:
    """Return whether a database exception should be retried."""
    if isinstance(exc, TimeoutError | OperationalError):
        return True
    if isinstance(exc, DBAPIError):
        sqlstate = getattr(getattr(exc, "orig", None), "sqlstate", None)
        if sqlstate in RETRYABLE_SQLSTATES:
            return True
        if isinstance(sqlstate, str) and sqlstate.startswith(RETRYABLE_SQLSTATE_PREFIXES):
            return True
    return False


def retry_async(
    attempts: int = 3,
    initial_delay_seconds: float = 0.05,
    max_delay_seconds: float = 1.0,
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Decorate an async database operation with retry behavior."""

    def decorator(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        """Wrap an async function with retry behavior."""

        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            delay = initial_delay_seconds
            for attempt in range(1, attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as exc:
                    if attempt >= attempts or not is_retryable_database_error(exc):
                        logger.warning(
                            "database_retry_exhausted",
                            function=func.__name__,
                            attempt=attempt,
                            error=str(exc),
                        )
                        raise
                    logger.warning(
                        "database_retry_scheduled",
                        function=func.__name__,
                        attempt=attempt,
                        delay_seconds=delay,
                    )
                    await asyncio.sleep(delay)
                    delay = min(delay * 2, max_delay_seconds)
            raise RuntimeError("unreachable retry state")

        return wrapper

    return decorator
