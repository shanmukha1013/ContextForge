"""
High-level storage service orchestrating validation, metadata, and providers.
"""
import uuid
from typing import BinaryIO, Optional
from pathlib import Path

from src.contextforge.infrastructure.storage.provider import StorageProvider
from src.contextforge.infrastructure.storage.schemas import (
    UploadRequest, UploadResponse, StorageMetadata
)
from src.contextforge.infrastructure.storage.validators import StorageValidator
from src.contextforge.infrastructure.storage.checksum import ChecksumGenerator
from src.contextforge.infrastructure.storage.metadata import MetadataService
from src.contextforge.infrastructure.storage.metrics import StorageMetrics

class StorageService:
    """Orchestrates storage operations, validation, and metadata."""
    
    def __init__(self, provider: StorageProvider, metrics: StorageMetrics):
        self.provider = provider
        self.metrics = metrics

    def _generate_path(self, request: UploadRequest) -> str:
        """Generates a UUID-based path to prevent collisions."""
        safe_filename = StorageValidator.sanitize_filename(request.filename)
        
        parts = []
        if request.workspace_id:
            parts.append(request.workspace_id)
        if request.collection_id:
            parts.append(request.collection_id)
            
        parts.append(str(uuid.uuid4()))
        parts.append(safe_filename)
        
        return "/".join(parts)

    async def upload(self, request: UploadRequest, data: BinaryIO) -> UploadResponse:
        """
        Validates, calculates checksum, and uploads a file to the storage provider.
        """
        # Read the file to determine its size and calculate checksum
        data.seek(0, 2)  # Seek to end
        size_bytes = data.tell()
        data.seek(0)     # Reset to beginning
        
        # Validation
        StorageValidator.validate_file_size(size_bytes)
        StorageValidator.validate_mime_type(request.mime_type)
        
        # Checksum calculation
        checksum = ChecksumGenerator.generate_sha256(data)
        
        # Generate storage path
        storage_path = self._generate_path(request)
        
        # Prepare Metadata
        metadata = StorageMetadata(
            filename=Path(storage_path).name,
            original_filename=request.filename,
            mime_type=request.mime_type,
            size_bytes=size_bytes,
            checksum_sha256=checksum,
            uploaded_by=request.uploaded_by,
            workspace_id=request.workspace_id,
            collection_id=request.collection_id
        )
        
        # Convert metadata for provider
        provider_metadata = MetadataService.to_dict(metadata)
        
        # Upload using the provider
        await self.provider.upload(
            bucket=request.bucket,
            path=storage_path,
            data=data,
            size=size_bytes,
            content_type=request.mime_type,
            metadata=provider_metadata
        )
        
        self.metrics.record_upload(size_bytes)
        
        return UploadResponse(
            bucket=request.bucket,
            path=storage_path,
            metadata=metadata
        )

    async def download(self, bucket: str, path: str) -> BinaryIO:
        """Downloads an object."""
        StorageValidator.validate_path(path)
        stream = await self.provider.download(bucket, path)
        self.metrics.record_download()
        return stream

    async def delete(self, bucket: str, path: str) -> None:
        """Deletes an object."""
        StorageValidator.validate_path(path)
        await self.provider.delete(bucket, path)
        self.metrics.record_delete()
        
    async def get_metadata(self, bucket: str, path: str) -> StorageMetadata:
        """Retrieves metadata for an object."""
        StorageValidator.validate_path(path)
        head_data = await self.provider.head(bucket, path)
        
        # In a real implementation, you would extract the metadata dictionary
        # from the head_data specific to the provider format.
        # For MinIO, it's usually under 'metadata'.
        raw_meta = head_data.get("metadata", {})
        return MetadataService.from_dict(raw_meta)
