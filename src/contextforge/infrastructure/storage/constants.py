"""
Constants for the ContextForge storage module.
"""

from typing import Set

# Common Buckets
BUCKET_DOCUMENTS = "documents"
BUCKET_EXPORTS = "exports"
BUCKET_AVATARS = "avatars"
BUCKET_ATTACHMENTS = "attachments"
BUCKET_TEMP = "temp"
BUCKET_BACKUPS = "backups"
BUCKET_LOGS = "logs"

# Storage Providers
PROVIDER_LOCAL = "local"
PROVIDER_MINIO = "minio"
PROVIDER_S3 = "s3"
PROVIDER_AZURE = "azure"
PROVIDER_GCS = "gcs"

# Validation
MAX_UPLOAD_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB
ALLOWED_MIME_TYPES: Set[str] = {
    "application/pdf",
    "text/plain",
    "text/markdown",
    "text/csv",
    "application/json",
    "image/jpeg",
    "image/png",
    "image/webp"
}

# Multipart
MULTIPART_CHUNK_SIZE = 10 * 1024 * 1024 # 10 MB
