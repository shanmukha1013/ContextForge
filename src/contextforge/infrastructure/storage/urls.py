"""
Signed URL generation services.
"""
from datetime import timedelta, datetime
from src.contextforge.infrastructure.storage.provider import StorageProvider
from src.contextforge.infrastructure.storage.schemas import SignedURLRequest, SignedURLResponse

class SignedURLService:
    """Service for generating temporary, signed URLs."""
    
    def __init__(self, provider: StorageProvider):
        self.provider = provider

    async def generate_signed_url(self, request: SignedURLRequest) -> SignedURLResponse:
        """
        Generates a signed URL based on the request parameters.
        """
        expires_delta = timedelta(seconds=request.expires_in_seconds)
        
        url = await self.provider.generate_signed_url(
            bucket=request.bucket,
            path=request.path,
            method=request.method,
            expires=expires_delta
        )
        
        expires_at = datetime.utcnow() + expires_delta
        
        return SignedURLResponse(
            url=url,
            expires_at=expires_at,
            method=request.method
        )
