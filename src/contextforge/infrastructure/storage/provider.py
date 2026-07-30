"""
Abstract Base Class for Storage Providers.
"""
from abc import ABC, abstractmethod
from typing import BinaryIO, List, Dict, Any, Optional
from datetime import timedelta

class StorageProvider(ABC):
    """
    Abstract interface for object storage providers.
    All concrete providers (Local, MinIO, S3, Azure, GCS) must implement this interface.
    """

    @abstractmethod
    async def upload(self, bucket: str, path: str, data: BinaryIO, size: int = -1, content_type: str = "application/octet-stream", metadata: Optional[Dict[str, str]] = None) -> None:
        """Uploads an object to the specified bucket and path."""
        pass

    @abstractmethod
    async def download(self, bucket: str, path: str) -> BinaryIO:
        """Downloads an object and returns a readable stream."""
        pass

    @abstractmethod
    async def delete(self, bucket: str, path: str) -> None:
        """Deletes an object from the specified bucket and path."""
        pass

    @abstractmethod
    async def exists(self, bucket: str, path: str) -> bool:
        """Checks if an object exists."""
        pass

    @abstractmethod
    async def list(self, bucket: str, prefix: str = "") -> List[str]:
        """Lists objects in a bucket, optionally filtered by a prefix."""
        pass

    @abstractmethod
    async def copy(self, source_bucket: str, source_path: str, dest_bucket: str, dest_path: str) -> None:
        """Copies an object from one location to another."""
        pass

    @abstractmethod
    async def move(self, source_bucket: str, source_path: str, dest_bucket: str, dest_path: str) -> None:
        """Moves an object from one location to another."""
        pass

    @abstractmethod
    async def rename(self, bucket: str, old_path: str, new_path: str) -> None:
        """Renames an object within the same bucket."""
        pass

    @abstractmethod
    async def head(self, bucket: str, path: str) -> Dict[str, Any]:
        """Retrieves metadata for an object without downloading it."""
        pass

    @abstractmethod
    async def stat(self, bucket: str, path: str) -> Dict[str, Any]:
        """Retrieves statistics about an object."""
        pass

    @abstractmethod
    async def generate_signed_url(self, bucket: str, path: str, method: str = "GET", expires: timedelta = timedelta(hours=1)) -> str:
        """Generates a pre-signed URL for temporary access."""
        pass

    @abstractmethod
    async def create_bucket(self, bucket: str) -> None:
        """Creates a new bucket."""
        pass

    @abstractmethod
    async def delete_bucket(self, bucket: str) -> None:
        """Deletes an existing bucket."""
        pass

    @abstractmethod
    async def bucket_exists(self, bucket: str) -> bool:
        """Checks if a bucket exists."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Checks the health and connectivity of the storage provider."""
        pass
