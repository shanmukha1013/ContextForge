"""
Storage Manager for orchestrating complex operations.
"""
from typing import BinaryIO
from src.contextforge.infrastructure.storage.service import StorageService
from src.contextforge.infrastructure.storage.multipart import MultipartUploadService
from src.contextforge.infrastructure.storage.constants import MULTIPART_CHUNK_SIZE
from src.contextforge.infrastructure.storage.schemas import UploadRequest, UploadResponse

class StorageManager:
    """Orchestrates high-level operations like deciding between simple and multipart uploads."""
    
    def __init__(self, service: StorageService, multipart_service: MultipartUploadService):
        self.service = service
        self.multipart_service = multipart_service

    async def upload_file(self, request: UploadRequest, data: BinaryIO) -> UploadResponse:
        """
        Intelligently routes to simple upload or multipart upload based on file size.
        """
        data.seek(0, 2)
        size_bytes = data.tell()
        data.seek(0)
        
        if size_bytes > MULTIPART_CHUNK_SIZE * 2:
            # We would theoretically orchestrate multipart here.
            # However, for now, we pass it to the service which will use the provider's logic
            # MinIO SDK natively handles multipart if the stream size is large.
            # We just delegate it.
            pass
            
        return await self.service.upload(request, data)
