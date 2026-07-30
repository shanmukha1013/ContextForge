"""
Factory for creating storage providers based on configuration.
"""
from typing import Dict, Any
from src.contextforge.infrastructure.storage.provider import StorageProvider
from src.contextforge.infrastructure.storage.constants import (
    PROVIDER_LOCAL,
    PROVIDER_MINIO,
    PROVIDER_S3,
    PROVIDER_AZURE,
    PROVIDER_GCS
)
from src.contextforge.infrastructure.storage.providers.local import LocalStorageProvider
from src.contextforge.infrastructure.storage.providers.minio import MinioStorageProvider
from src.contextforge.infrastructure.storage.providers.s3 import S3StorageProvider
from src.contextforge.infrastructure.storage.providers.azure import AzureStorageProvider
from src.contextforge.infrastructure.storage.providers.gcs import GCSStorageProvider

class StorageFactory:
    """Factory to create storage provider instances."""

    @staticmethod
    def get_provider(provider_name: str, config: Dict[str, Any]) -> StorageProvider:
        """
        Creates and returns a storage provider based on the provider_name and config.
        """
        if provider_name == PROVIDER_LOCAL:
            base_path = config.get("base_path", "./storage_data")
            return LocalStorageProvider(base_path=base_path)
            
        elif provider_name == PROVIDER_MINIO:
            return MinioStorageProvider(
                endpoint=config["endpoint"],
                access_key=config["access_key"],
                secret_key=config["secret_key"],
                secure=config.get("secure", False)
            )
            
        elif provider_name == PROVIDER_S3:
            return S3StorageProvider(
                endpoint_url=config["endpoint_url"],
                access_key=config["access_key"],
                secret_key=config["secret_key"],
                region=config.get("region", "us-east-1")
            )
            
        elif provider_name == PROVIDER_AZURE:
            return AzureStorageProvider(
                connection_string=config["connection_string"]
            )
            
        elif provider_name == PROVIDER_GCS:
            return GCSStorageProvider(
                project_id=config["project_id"],
                credentials_path=config["credentials_path"]
            )
            
        else:
            raise ValueError(f"Unknown storage provider: {provider_name}")
