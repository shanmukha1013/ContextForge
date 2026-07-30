"""
Validation utilities for the storage layer.
"""
import os
from typing import BinaryIO
from src.contextforge.infrastructure.storage.constants import ALLOWED_MIME_TYPES, MAX_UPLOAD_SIZE_BYTES
from src.contextforge.infrastructure.storage.exceptions import InvalidFile, InvalidMimeType

class StorageValidator:
    """Validator for storage operations."""
    
    @staticmethod
    def validate_mime_type(mime_type: str) -> None:
        """Validates if a MIME type is allowed."""
        if mime_type not in ALLOWED_MIME_TYPES:
            raise InvalidMimeType(f"MIME type '{mime_type}' is not allowed. Allowed types: {', '.join(ALLOWED_MIME_TYPES)}")

    @staticmethod
    def validate_file_size(size_bytes: int) -> None:
        """Validates if a file size is within limits."""
        if size_bytes > MAX_UPLOAD_SIZE_BYTES:
            raise InvalidFile(f"File size {size_bytes} exceeds maximum allowed size of {MAX_UPLOAD_SIZE_BYTES} bytes.")
        if size_bytes == 0:
            raise InvalidFile("Empty files are not allowed.")

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitizes a filename to prevent path traversal and unsafe characters."""
        # Remove path components
        base = os.path.basename(filename)
        # Keep alphanumeric, dash, underscore, dot
        safe_chars = [c for c in base if c.isalnum() or c in ('-', '_', '.')]
        safe_filename = "".join(safe_chars)
        
        if not safe_filename:
            raise InvalidFile("Filename is invalid after sanitization.")
            
        return safe_filename

    @staticmethod
    def validate_path(path: str) -> None:
        """Validates a storage path to prevent traversal."""
        if ".." in path or path.startswith("/"):
            raise InvalidFile("Invalid path detected. Path traversal is not allowed.")
