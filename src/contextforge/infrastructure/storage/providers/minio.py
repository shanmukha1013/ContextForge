"""
MinIO Storage Provider.
"""
from typing import BinaryIO, List, Dict, Any, Optional
from datetime import timedelta
import io

from minio import Minio
from minio.error import S3Error

from src.contextforge.infrastructure.storage.providers.base import BaseStorageProvider
from src.contextforge.infrastructure.storage.exceptions import BucketNotFound, ObjectNotFound, UploadFailed, DeleteFailed

class MinioStorageProvider(BaseStorageProvider):
    """
    Implements object storage using MinIO SDK.
    """
    
    def __init__(self, endpoint: str, access_key: str, secret_key: str, secure: bool = False):
        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )

    def _handle_error(self, e: S3Error, bucket: str = "", path: str = ""):
        code = e.code
        if code == "NoSuchBucket":
            raise BucketNotFound(f"Bucket '{bucket}' not found.")
        elif code == "NoSuchKey":
            raise ObjectNotFound(f"Object '{path}' not found in bucket '{bucket}'.")
        else:
            raise Exception(f"MinIO error: {e.message}")

    async def upload(self, bucket: str, path: str, data: BinaryIO, size: int = -1, content_type: str = "application/octet-stream", metadata: Optional[Dict[str, str]] = None) -> None:
        try:
            # Minio client block, but typically used in threadpools or via wrappers in async frameworks.
            # Using basic put_object. For production async, consider aiobotocore or run_in_executor.
            # Since size might be -1, minio needs to know it if we use put_object, or we use stream.
            if size == -1:
                # To support unknown size we need part size. We will use a default part size.
                self.client.put_object(
                    bucket_name=bucket,
                    object_name=path,
                    data=data,
                    length=-1,
                    part_size=10*1024*1024,
                    content_type=content_type,
                    metadata=metadata
                )
            else:
                self.client.put_object(
                    bucket_name=bucket,
                    object_name=path,
                    data=data,
                    length=size,
                    content_type=content_type,
                    metadata=metadata
                )
        except S3Error as e:
            self._handle_error(e, bucket, path)
        except Exception as e:
            raise UploadFailed(f"Upload failed: {str(e)}")

    async def download(self, bucket: str, path: str) -> BinaryIO:
        try:
            response = self.client.get_object(bucket, path)
            # Read all into memory or return the response to be streamed (requires careful closing)
            # In real async, we'd wrap the urllib3 response to be async iterable.
            # Here we'll return the response and let the caller manage it.
            return response
        except S3Error as e:
            self._handle_error(e, bucket, path)

    async def delete(self, bucket: str, path: str) -> None:
        try:
            self.client.remove_object(bucket, path)
        except S3Error as e:
            self._handle_error(e, bucket, path)
        except Exception as e:
            raise DeleteFailed(f"Delete failed: {str(e)}")

    async def exists(self, bucket: str, path: str) -> bool:
        try:
            self.client.stat_object(bucket, path)
            return True
        except S3Error as e:
            if e.code == "NoSuchKey":
                return False
            self._handle_error(e, bucket, path)
            return False

    async def list(self, bucket: str, prefix: str = "") -> List[str]:
        try:
            objects = self.client.list_objects(bucket, prefix=prefix, recursive=True)
            return [obj.object_name for obj in objects]
        except S3Error as e:
            self._handle_error(e, bucket)
            return []

    async def copy(self, source_bucket: str, source_path: str, dest_bucket: str, dest_path: str) -> None:
        try:
            from minio.commonconfig import CopySource
            source = CopySource(source_bucket, source_path)
            self.client.copy_object(dest_bucket, dest_path, source)
        except S3Error as e:
            self._handle_error(e, source_bucket, source_path)

    async def head(self, bucket: str, path: str) -> Dict[str, Any]:
        return await self.stat(bucket, path)

    async def stat(self, bucket: str, path: str) -> Dict[str, Any]:
        try:
            stat = self.client.stat_object(bucket, path)
            return {
                "size": stat.size,
                "content_type": stat.content_type,
                "metadata": stat.metadata,
                "last_modified": stat.last_modified
            }
        except S3Error as e:
            self._handle_error(e, bucket, path)
            return {}

    async def generate_signed_url(self, bucket: str, path: str, method: str = "GET", expires: timedelta = timedelta(hours=1)) -> str:
        try:
            return self.client.get_presigned_url(
                method,
                bucket,
                path,
                expires=expires
            )
        except S3Error as e:
            self._handle_error(e, bucket, path)
            return ""

    async def create_bucket(self, bucket: str) -> None:
        try:
            if not self.client.bucket_exists(bucket):
                self.client.make_bucket(bucket)
        except S3Error as e:
            self._handle_error(e, bucket)

    async def delete_bucket(self, bucket: str) -> None:
        try:
            if self.client.bucket_exists(bucket):
                self.client.remove_bucket(bucket)
        except S3Error as e:
            self._handle_error(e, bucket)

    async def bucket_exists(self, bucket: str) -> bool:
        try:
            return self.client.bucket_exists(bucket)
        except S3Error as e:
            self._handle_error(e, bucket)
            return False

    async def health_check(self) -> bool:
        try:
            # Simple list buckets operation to check connectivity
            self.client.list_buckets()
            return True
        except Exception:
            return False
