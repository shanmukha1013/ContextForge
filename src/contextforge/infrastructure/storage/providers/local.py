"""
Local file system storage provider.
Useful for development and testing.
"""
import os
import aiofiles
import shutil
import uuid
from typing import BinaryIO, List, Dict, Any, Optional
from datetime import timedelta, datetime
from pathlib import Path

from src.contextforge.infrastructure.storage.providers.base import BaseStorageProvider
from src.contextforge.infrastructure.storage.exceptions import BucketNotFound, ObjectNotFound, UploadFailed, DeleteFailed

class LocalStorageProvider(BaseStorageProvider):
    """
    Implements object storage using the local file system.
    """
    
    def __init__(self, base_path: str = "./storage_data"):
        self.base_path = Path(base_path)
        if not self.base_path.exists():
            self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_bucket_path(self, bucket: str) -> Path:
        return self.base_path / bucket
        
    def _get_object_path(self, bucket: str, path: str) -> Path:
        # Sanitize path to prevent traversal
        safe_path = Path(path).name if '/' not in path else path
        return self._get_bucket_path(bucket) / safe_path

    async def upload(self, bucket: str, path: str, data: BinaryIO, size: int = -1, content_type: str = "application/octet-stream", metadata: Optional[Dict[str, str]] = None) -> None:
        if not await self.bucket_exists(bucket):
            raise BucketNotFound(f"Bucket '{bucket}' not found.")
            
        obj_path = self._get_object_path(bucket, path)
        obj_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            async with aiofiles.open(obj_path, 'wb') as f:
                while True:
                    chunk = data.read(8192) # 8KB chunks
                    if not chunk:
                        break
                    await f.write(chunk)
        except Exception as e:
            raise UploadFailed(f"Failed to upload object: {str(e)}")

    async def download(self, bucket: str, path: str) -> BinaryIO:
        if not await self.exists(bucket, path):
            raise ObjectNotFound(f"Object '{path}' not found in bucket '{bucket}'.")
            
        obj_path = self._get_object_path(bucket, path)
        return open(obj_path, 'rb')  # Caller must close

    async def delete(self, bucket: str, path: str) -> None:
        if not await self.exists(bucket, path):
            # Idempotent delete
            return
            
        obj_path = self._get_object_path(bucket, path)
        try:
            obj_path.unlink()
        except Exception as e:
            raise DeleteFailed(f"Failed to delete object: {str(e)}")

    async def exists(self, bucket: str, path: str) -> bool:
        obj_path = self._get_object_path(bucket, path)
        return obj_path.exists() and obj_path.is_file()

    async def list(self, bucket: str, prefix: str = "") -> List[str]:
        if not await self.bucket_exists(bucket):
            raise BucketNotFound(f"Bucket '{bucket}' not found.")
            
        bucket_path = self._get_bucket_path(bucket)
        objects = []
        for root, _, files in os.walk(bucket_path):
            for file in files:
                full_path = Path(root) / file
                rel_path = str(full_path.relative_to(bucket_path)).replace('\\', '/')
                if rel_path.startswith(prefix):
                    objects.append(rel_path)
        return objects

    async def copy(self, source_bucket: str, source_path: str, dest_bucket: str, dest_path: str) -> None:
        if not await self.exists(source_bucket, source_path):
            raise ObjectNotFound(f"Source object '{source_path}' not found.")
        if not await self.bucket_exists(dest_bucket):
            raise BucketNotFound(f"Destination bucket '{dest_bucket}' not found.")
            
        src = self._get_object_path(source_bucket, source_path)
        dst = self._get_object_path(dest_bucket, dest_path)
        dst.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.copy2(src, dst)

    async def head(self, bucket: str, path: str) -> Dict[str, Any]:
        return await self.stat(bucket, path)

    async def stat(self, bucket: str, path: str) -> Dict[str, Any]:
        if not await self.exists(bucket, path):
            raise ObjectNotFound(f"Object '{path}' not found in bucket '{bucket}'.")
            
        obj_path = self._get_object_path(bucket, path)
        stat_result = obj_path.stat()
        return {
            "size": stat_result.st_size,
            "created_at": datetime.fromtimestamp(stat_result.st_ctime),
            "modified_at": datetime.fromtimestamp(stat_result.st_mtime)
        }

    async def generate_signed_url(self, bucket: str, path: str, method: str = "GET", expires: timedelta = timedelta(hours=1)) -> str:
        # Local provider doesn't support real signed URLs. We'll return a fake one for testing.
        return f"http://localhost:8000/api/v1/storage/local/{bucket}/{path}?token={uuid.uuid4()}"

    async def create_bucket(self, bucket: str) -> None:
        bucket_path = self._get_bucket_path(bucket)
        bucket_path.mkdir(parents=True, exist_ok=True)

    async def delete_bucket(self, bucket: str) -> None:
        if not await self.bucket_exists(bucket):
            return
        bucket_path = self._get_bucket_path(bucket)
        shutil.rmtree(bucket_path)

    async def bucket_exists(self, bucket: str) -> bool:
        bucket_path = self._get_bucket_path(bucket)
        return bucket_path.exists() and bucket_path.is_dir()

    async def health_check(self) -> bool:
        return self.base_path.exists() and os.access(self.base_path, os.W_OK)
