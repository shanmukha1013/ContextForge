"""Standard API error response schemas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field
import structlog

logger = structlog.get_logger(__name__)


class ErrorBody(BaseModel):
    """Machine-readable API error body."""

    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    """Standard unsuccessful API response."""

    model_config = ConfigDict(extra="forbid")

    success: bool = False
    error: ErrorBody
