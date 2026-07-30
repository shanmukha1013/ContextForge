"""FastAPI application factory and registration helpers."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import ORJSONResponse
import structlog

from app.api.middleware.exceptions import ExceptionSafetyMiddleware
from app.api.middleware.logging import AccessLogMiddleware
from app.api.middleware.processing_time import ProcessingTimeMiddleware
from app.api.middleware.request_id import RequestIdMiddleware
from app.api.routes import health, root
from app.api.routes.v1 import router as api_v1_router
from app.config.settings import Settings
from app.core.lifespan import create_lifespan
from app.exceptions.errors import ContextForgeError
from app.exceptions.handlers import (
    contextforge_error_handler,
    http_error_handler,
    unhandled_error_handler,
    validation_error_handler,
)
from app.logging.config import configure_logging

logger = structlog.get_logger(__name__)


def create_application(settings: Settings) -> FastAPI:
    """Create and configure the FastAPI application."""
    configure_logging(settings.logging.level, str(settings.logging.format))
    app = FastAPI(
        title=settings.app_name,
        version=settings.application.version,
        description="Production infrastructure foundation for ContextForge.",
        docs_url=settings.docs_url,
        redoc_url=settings.redoc_url,
        openapi_url=settings.openapi_url,
        default_response_class=ORJSONResponse,
        lifespan=create_lifespan(settings),
        openapi_tags=[
            {"name": "metadata", "description": "Service metadata endpoints."},
            {"name": "health", "description": "Health, liveness, and readiness endpoints."},
        ],
    )
    register_exception_handlers(app)
    register_middleware(app, settings)
    register_routes(app, settings)
    logger.info("fastapi_application_created")
    return app


def register_middleware(app: FastAPI, settings: Settings) -> None:
    """Register HTTP middleware in one place."""
    app.add_middleware(ExceptionSafetyMiddleware)
    app.add_middleware(AccessLogMiddleware)
    app.add_middleware(ProcessingTimeMiddleware, settings=settings)
    app.add_middleware(RequestIdMiddleware, settings=settings)
    app.add_middleware(GZipMiddleware, minimum_size=settings.gzip_minimum_size)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "OPTIONS"],
        allow_headers=["*"],
    )
    logger.info("middleware_registered")


def register_routes(app: FastAPI, settings: Settings) -> None:
    """Register root and versioned routes."""
    app.include_router(root.router, tags=["metadata"])
    app.include_router(health.router, tags=["health"])
    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
    logger.info("routes_registered", api_v1_prefix=settings.api_v1_prefix)


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers."""
    app.add_exception_handler(ContextForgeError, contextforge_error_handler)
    app.add_exception_handler(HTTPException, http_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)
    logger.info("exception_handlers_registered")
