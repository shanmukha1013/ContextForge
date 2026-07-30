"""
Pydantic schemas for the storage module.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field

class StorageMetadata(BaseModel):
    """Metadata associated with an object."""
    filename: str
    original_filename: str
    mime_type: str
    size_bytes: int
    checksum_sha256: str
    uploaded_by: Optional[str] = None
    workspace_id: Optional[str] = None
    collection_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_accessed: Optional[datetime] = None
    extra: Dict[str, Any] = Field(default_factory=dict)

class UploadRequest(BaseModel):
    """Request schema for uploading a file."""
    bucket: str
    filename: str
    mime_type: str
    workspace_id: Optional[str] = None
    collection_id: Optional[str] = None
    uploaded_by: Optional[str] = None

class UploadResponse(BaseModel):
    """Response schema after uploading a file."""
    bucket: str
    path: str
    metadata: StorageMetadata

class SignedURLRequest(BaseModel):
    """Request schema for generating a signed URL."""
    bucket: str
    path: str
    method: str = "GET"
    expires_in_seconds: int = 3600
    
class SignedURLResponse(BaseModel):
    """Response schema containing a signed URL."""
    url: str
    expires_at: datetime
    method: str
