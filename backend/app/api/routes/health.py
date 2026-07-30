"""Health, liveness, and readiness routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
import structlog

from app.api.dependencies.container import AppContainer, get_container
from app.schemas.health import HealthResponse, LiveResponse
from app.services.health import HealthService

logger = structlog.get_logger(__name__)

router = APIRouter()


@router.get("/live", response_model=LiveResponse, summary="Process liveness")
async def live(container: AppContainer = Depends(get_container)) -> LiveResponse:
    """Return a simple process heartbeat."""
    logger.debug("live_endpoint_called")
    return LiveResponse(service=container.settings.app_name)


@router.get("/health", response_model=HealthResponse, summary="Component health")
async def health(container: AppContainer = Depends(get_container)) -> HealthResponse:
    """Return initialized component health without deep dependency checks."""
    logger.debug("health_endpoint_called")
    return await HealthService(container).health()


@router.get("/ready", response_model=HealthResponse, summary="Dependency readiness")
async def ready(
    response: Response,
    container: AppContainer = Depends(get_container),
) -> HealthResponse:
    """Return dependency readiness for orchestration probes."""
    logger.debug("ready_endpoint_called")
    payload = await HealthService(container).ready()
    if not payload.success:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return payload
