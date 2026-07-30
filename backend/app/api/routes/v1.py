"""Versioned API router composition."""

from __future__ import annotations

from fastapi import APIRouter
import structlog

from app.api.routes import health, root

logger = structlog.get_logger(__name__)

router = APIRouter()
router.include_router(root.router, tags=["metadata"])
router.include_router(health.router, tags=["health"])

logger.info("api_v1_router_registered")
