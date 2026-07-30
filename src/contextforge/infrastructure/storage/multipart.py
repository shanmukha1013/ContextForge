"""
Multipart upload management.
"""
from typing import BinaryIO, List
from src.contextforge.infrastructure.storage.provider import StorageProvider

class MultipartUploadService:
    """Service to handle multipart uploads for large files."""
    
    def __init__(self, provider: StorageProvider):
        self.provider = provider
        
    async def init_multipart_upload(self, bucket: str, path: str) -> str:
        """Initializes a multipart upload and returns an upload ID."""
        # Placeholder: specific to provider implementations (S3/MinIO)
        # Boto3 provides create_multipart_upload
        raise NotImplementedError("Multipart not fully implemented in abstraction.")

    async def upload_part(self, bucket: str, path: str, upload_id: str, part_number: int, data: BinaryIO) -> str:
        """Uploads a part and returns an ETag."""
        raise NotImplementedError()
        
    async def complete_multipart_upload(self, bucket: str, path: str, upload_id: str, parts: List[dict]) -> None:
        """Completes the multipart upload."""
        raise NotImplementedError()

    async def abort_multipart_upload(self, bucket: str, path: str, upload_id: str) -> None:
        """Aborts a multipart upload."""
        raise NotImplementedError()
