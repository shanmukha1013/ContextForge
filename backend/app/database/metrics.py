"""Lightweight database metrics helpers."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncEngine
import structlog

logger = structlog.get_logger(__name__)


@dataclass(frozen=True, slots=True)
class PoolMetrics:
    """Connection pool metrics captured from SQLAlchemy."""

    checked_in: int | None
    checked_out: int | None
    overflow: int | None
    size: int | None

    def as_dict(self) -> dict[str, int | None]:
        """Return metrics as a serializable dictionary."""
        return {
            "checked_in": self.checked_in,
            "checked_out": self.checked_out,
            "overflow": self.overflow,
            "size": self.size,
        }


def collect_pool_metrics(engine: AsyncEngine) -> PoolMetrics:
    """Collect best-effort pool metrics from an async engine."""
    pool = engine.sync_engine.pool
    metrics = PoolMetrics(
        checked_in=_call_pool_metric(pool, "checkedin"),
        checked_out=_call_pool_metric(pool, "checkedout"),
        overflow=_call_pool_metric(pool, "overflow"),
        size=_call_pool_metric(pool, "size"),
    )
    logger.debug("database_pool_metrics_collected", metrics=metrics.as_dict())
    return metrics


def _call_pool_metric(pool: object, name: str) -> int | None:
    """Call a pool metric method when available."""
    metric = getattr(pool, name, None)
    if callable(metric):
        try:
            return int(metric())
        except Exception as exc:
            logger.debug("database_pool_metric_unavailable", metric=name, error=str(exc))
    return None
