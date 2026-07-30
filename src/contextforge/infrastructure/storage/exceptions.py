"""
Exceptions for the ContextForge storage module.
"""

class StorageError(Exception):
    """Base exception for all storage-related errors."""
    pass

class BucketNotFound(StorageError):
    """Raised when a specified bucket does not exist."""
    pass

class ObjectNotFound(StorageError):
    """Raised when a specified object does not exist."""
    pass

class UploadFailed(StorageError):
    """Raised when an object upload fails."""
    pass

class DownloadFailed(StorageError):
    """Raised when an object download fails."""
    pass

class DeleteFailed(StorageError):
    """Raised when an object deletion fails."""
    pass

class CopyFailed(StorageError):
    """Raised when an object copy fails."""
    pass

class MoveFailed(StorageError):
    """Raised when an object move fails."""
    pass

class InvalidFile(StorageError):
    """Raised when a file is invalid (e.g. empty)."""
    pass

class InvalidMimeType(StorageError):
    """Raised when a file has an unsupported MIME type."""
    pass

class StorageUnavailable(StorageError):
    """Raised when the storage provider is unreachable."""
    pass
