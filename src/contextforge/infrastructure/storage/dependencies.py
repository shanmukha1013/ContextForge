"""
FastAPI dependencies for the storage layer.
"""
from typing import Generator
from fastapi import Request
from src.contextforge.infrastructure.storage.provider import StorageProvider
from src.contextforge.infrastructure.storage.factory import StorageFactory
from src.contextforge.infrastructure.storage.service import StorageService
from src.contextforge.infrastructure.storage.metrics import StorageMetrics
from src.contextforge.infrastructure.storage.health import StorageHealth
from src.contextforge.infrastructure.storage.urls import SignedURLService

# A global instance for metrics, ideally initialized once on startup
_metrics_instance = StorageMetrics()

def get_storage_provider(request: Request) -> StorageProvider:
    """
    Returns the configured StorageProvider instance.
    In a real app, config would be loaded from environment or a config service.
    """
    # Placeholder config loading. Real app uses pydantic BaseSettings.
    config = {
        "provider": request.app.state.config.get("STORAGE_PROVIDER", "local"),
        "base_path": request.app.state.config.get("STORAGE_BASE_PATH", "./storage_data"),
        "endpoint": request.app.state.config.get("MINIO_ENDPOINT", "localhost:9000"),
        "access_key": request.app.state.config.get("MINIO_ACCESS_KEY", "minioadmin"),
        "secret_key": request.app.state.config.get("MINIO_SECRET_KEY", "minioadmin"),
        "secure": request.app.state.config.get("MINIO_SECURE", False) == "True",
    }
    
    return StorageFactory.get_provider(config["provider"], config)

def get_storage_metrics() -> StorageMetrics:
    """Returns the StorageMetrics instance."""
    return _metrics_instance

def get_storage_service(
    provider: StorageProvider = None,
    metrics: StorageMetrics = None
) -> StorageService:
    """Returns a configured StorageService instance."""
    # In FastAPI, we would use Depends() here, but for simplicity we allow manual injection
    return StorageService(provider=provider, metrics=metrics)

def get_signed_url_service(provider: StorageProvider = None) -> SignedURLService:
    """Returns a configured SignedURLService."""
    return SignedURLService(provider=provider)
    
def get_storage_health(provider: StorageProvider = None) -> StorageHealth:
    """Returns a configured StorageHealth service."""
    return StorageHealth(provider=provider)
