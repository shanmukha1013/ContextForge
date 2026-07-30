"""
Base implementation for storage providers.
"""
from src.contextforge.infrastructure.storage.provider import StorageProvider

class BaseStorageProvider(StorageProvider):
    """
    Base class providing common functionality for storage providers.
    """
    
    async def move(self, source_bucket: str, source_path: str, dest_bucket: str, dest_path: str) -> None:
        """
        Moves an object by copying it and then deleting the source.
        This provides a default implementation for providers that don't have a native move operation.
        """
        await self.copy(source_bucket, source_path, dest_bucket, dest_path)
        await self.delete(source_bucket, source_path)

    async def rename(self, bucket: str, old_path: str, new_path: str) -> None:
        """
        Renames an object within the same bucket.
        """
        await self.move(bucket, old_path, bucket, new_path)
