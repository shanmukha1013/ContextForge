"""
Storage health checks.
"""
from typing import Dict, Any
from src.contextforge.infrastructure.storage.provider import StorageProvider

class StorageHealth:
    """Service to check the health of the storage subsystem."""
    
    def __init__(self, provider: StorageProvider):
        self.provider = provider

    async def check_health(self) -> Dict[str, Any]:
        """
        Performs a health check on the storage provider.
        """
        is_healthy = await self.provider.health_check()
        status = "healthy" if is_healthy else "unhealthy"
        
        return {
            "status": status,
            "provider": self.provider.__class__.__name__
        }
