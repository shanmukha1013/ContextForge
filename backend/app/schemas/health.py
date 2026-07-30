"""Health endpoint response schemas."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
import structlog

logger = structlog.get_logger(__name__)

ComponentState = Literal["ok", "degraded", "unavailable", "unknown"]


class ComponentHealth(BaseModel):
    """Health state for a single infrastructure component."""

    model_config = ConfigDict(extra="forbid")

    status: ComponentState
    latency_ms: float | None = None
    details: dict[str, str] = Field(default_factory=dict)


class HealthResponse(BaseModel):
    """Structured health response for orchestration and operators."""

    model_config = ConfigDict(extra="forbid")

    success: bool
    status: ComponentState
    service: str
    environment: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    components: dict[str, ComponentHealth] = Field(default_factory=dict)


class LiveResponse(BaseModel):
    """Simple process liveness response."""

    model_config = ConfigDict(extra="forbid")

    success: bool = True
    status: Literal["ok"] = "ok"
    service: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
