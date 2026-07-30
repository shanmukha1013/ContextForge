"""Async SQLAlchemy engine lifecycle management."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from sqlalchemy import event, text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
import structlog

from app.config.settings import Settings
from app.database.exceptions import DatabaseConnectionError
from app.database.metrics import collect_pool_metrics
from app.schemas.health import ComponentHealth

logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class DatabaseEngineManager:
    """Own the SQLAlchemy async engine lifecycle."""

    settings: Settings
    engine: AsyncEngine | None = None

    async def connect(self) -> None:
        """Initialize the async database engine."""
        if self.engine is not None:
            logger.warning("database_engine_already_initialized")
            return
        try:
            self.engine = create_async_engine(
                self.settings.postgres_dsn,
                pool_pre_ping=True,
                pool_size=self.settings.database.pool_size,
                max_overflow=self.settings.database.max_overflow,
                pool_timeout=self.settings.database.pool_timeout_seconds,
                pool_recycle=self.settings.database.pool_recycle_seconds,
                echo=self.settings.database.echo_sql,
            )
            register_query_logging(self.engine, self.settings.database.slow_query_ms)
            logger.info(
                "database_engine_initialized",
                pool_size=self.settings.database.pool_size,
                max_overflow=self.settings.database.max_overflow,
            )
        except Exception as exc:
            logger.exception("database_engine_initialization_failed", error=str(exc))
            raise DatabaseConnectionError("failed to initialize database engine") from exc

    async def close(self) -> None:
        """Dispose the async database engine."""
        if self.engine is None:
            logger.info("database_engine_not_initialized")
            return
        await self.engine.dispose()
        self.engine = None
        logger.info("database_engine_disposed")

    async def health(self) -> ComponentHealth:
        """Check database connectivity with pool metrics and latency."""
        if self.engine is None:
            return ComponentHealth(status="unknown", details={"reason": "engine_not_initialized"})
        started = time.perf_counter()
        try:
            async with self.engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
            latency_ms = (time.perf_counter() - started) * 1000
            metrics = collect_pool_metrics(self.engine).as_dict()
            return ComponentHealth(
                status="ok",
                latency_ms=round(latency_ms, 3),
                details={key: str(value) for key, value in metrics.items()},
            )
        except Exception as exc:
            logger.warning("database_health_check_failed", error=str(exc))
            latency_ms = (time.perf_counter() - started) * 1000
            return ComponentHealth(
                status="unavailable",
                latency_ms=round(latency_ms, 3),
                details={"error": exc.__class__.__name__},
            )


def register_query_logging(engine: AsyncEngine, slow_query_ms: int) -> None:
    """Register SQLAlchemy query logging listeners on the sync engine."""

    @event.listens_for(engine.sync_engine, "before_cursor_execute")
    def before_cursor_execute(
        conn: Connection,
        cursor: object,
        statement: str,
        parameters: object,
        context: Any,
        executemany: bool,
    ) -> None:
        """Capture query start time."""
        context._query_start_time = time.perf_counter()

    @event.listens_for(engine.sync_engine, "after_cursor_execute")
    def after_cursor_execute(
        conn: Connection,
        cursor: object,
        statement: str,
        parameters: object,
        context: Any,
        executemany: bool,
    ) -> None:
        """Log query duration and slow query warnings."""
        started = getattr(context, "_query_start_time", None)
        if started is None:
            return
        duration_ms = (time.perf_counter() - started) * 1000
        event_name = "database_slow_query" if duration_ms >= slow_query_ms else "database_query"
        log = logger.warning if duration_ms >= slow_query_ms else logger.debug
        log(
            event_name,
            duration_ms=round(duration_ms, 3),
            statement=statement,
            executemany=executemany,
        )

    @event.listens_for(engine.sync_engine, "handle_error")
    def handle_error(exception_context: Any) -> None:
        """Log database execution errors."""
        logger.error(
            "database_query_error",
            statement=exception_context.statement,
            error=str(exception_context.original_exception),
        )
