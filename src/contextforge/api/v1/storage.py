"""
API endpoints for storage operations.
"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional
from io import BytesIO

from src.contextforge.infrastructure.storage.schemas import (
    UploadRequest, UploadResponse, StorageMetadata, SignedURLRequest, SignedURLResponse
)
from src.contextforge.infrastructure.storage.service import StorageService
from src.contextforge.infrastructure.storage.urls import SignedURLService
from src.contextforge.infrastructure.storage.health import StorageHealth
from src.contextforge.infrastructure.storage.exceptions import (
    StorageError, BucketNotFound, ObjectNotFound, InvalidFile, InvalidMimeType
)
from src.contextforge.infrastructure.storage.dependencies import (
    get_storage_service, get_signed_url_service, get_storage_health
)

router = APIRouter(prefix="/storage", tags=["storage"])

@router.post("/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    bucket: str = Form(...),
    workspace_id: Optional[str] = Form(None),
    collection_id: Optional[str] = Form(None),
    uploaded_by: Optional[str] = Form(None),
    service: StorageService = Depends(get_storage_service)
):
    """Uploads a file to the specified bucket."""
    request = UploadRequest(
        bucket=bucket,
        filename=file.filename,
        mime_type=file.content_type or "application/octet-stream",
        workspace_id=workspace_id,
        collection_id=collection_id,
        uploaded_by=uploaded_by
    )
    
    try:
        # Wrap fastapi file in a way that allows seeking
        file_bytes = await file.read()
        file_stream = BytesIO(file_bytes)
        
        response = await service.upload(request, file_stream)
        return response
    except InvalidFile as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidMimeType as e:
        raise HTTPException(status_code=415, detail=str(e))
    except BucketNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except StorageError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/download/{bucket}/{path:path}")
async def download_file(
    bucket: str,
    path: str,
    service: StorageService = Depends(get_storage_service)
):
    """Downloads a file from the specified bucket."""
    try:
        stream = await service.download(bucket, path)
        metadata = await service.get_metadata(bucket, path)
        
        # FastAPI StreamingResponse takes a generator or async generator, 
        # but since MinIO's stream is a urllib3 response, it acts like a file-like object.
        # However, for LocalProvider we return an open file. We can stream it.
        def iterfile():
            yield from stream
            stream.close()
            
        return StreamingResponse(
            iterfile(),
            media_type=metadata.mime_type,
            headers={
                "Content-Disposition": f'attachment; filename="{metadata.original_filename}"'
            }
        )
    except ObjectNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except StorageError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{bucket}/{path:path}", status_code=204)
async def delete_file(
    bucket: str,
    path: str,
    service: StorageService = Depends(get_storage_service)
):
    """Deletes a file from the specified bucket."""
    try:
        await service.delete(bucket, path)
    except StorageError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metadata/{bucket}/{path:path}", response_model=StorageMetadata)
async def get_metadata(
    bucket: str,
    path: str,
    service: StorageService = Depends(get_storage_service)
):
    """Retrieves metadata for a specific file."""
    try:
        return await service.get_metadata(bucket, path)
    except ObjectNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except StorageError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/signed-url", response_model=SignedURLResponse)
async def generate_signed_url(
    request: SignedURLRequest,
    url_service: SignedURLService = Depends(get_signed_url_service)
):
    """Generates a signed URL for temporary access."""
    try:
        return await url_service.generate_signed_url(request)
    except StorageError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check(
    health_service: StorageHealth = Depends(get_storage_health)
):
    """Checks the health of the storage subsystem."""
    return await health_service.check_health()
