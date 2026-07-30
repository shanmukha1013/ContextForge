"""Root endpoint response schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict
import structlog

logger = structlog.get_logger(__name__)


class RootResponse(BaseModel):
    """Root API response payload."""

    model_config = ConfigDict(extra="forbid")

    success: bool = True
    service: str
    environment: str
    api_version: str
    docs_url: str | None
