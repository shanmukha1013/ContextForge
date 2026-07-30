"""
Checksum calculation utilities.
"""
import hashlib
from typing import BinaryIO

class ChecksumGenerator:
    """Utility for generating checksums."""

    @staticmethod
    def generate_sha256(data: BinaryIO, chunk_size: int = 8192) -> str:
        """
        Generates a SHA-256 checksum for the given binary stream.
        Resets the stream position after calculation.
        """
        sha256_hash = hashlib.sha256()
        
        # Remember the original position
        original_pos = data.tell()
        
        # Read from beginning
        data.seek(0)
        
        for byte_block in iter(lambda: data.read(chunk_size), b""):
            sha256_hash.update(byte_block)
            
        # Reset position
        data.seek(original_pos)
        
        return sha256_hash.hexdigest()
