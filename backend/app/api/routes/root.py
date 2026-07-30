"""Root API routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends
import structlog

from app.api.dependencies.container import get_settings
from app.config.settings import Settings
from app.schemas.root import RootResponse

logger = structlog.get_logger(__name__)

router = APIRouter()


@router.get("/", response_model=RootResponse, summary="Service metadata")
async def root(settings: Settings = Depends(get_settings)) -> RootResponse:
    """Return basic service metadata."""
    logger.debug("root_endpoint_called")
    return RootResponse(
        service=settings.app_name,
        environment=settings.environment,
        api_version="v1",
        docs_url=settings.docs_url,
    )
