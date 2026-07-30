"""
Metadata management for the storage layer.
"""
import json
from typing import Dict, Any
from src.contextforge.infrastructure.storage.schemas import StorageMetadata

class MetadataService:
    """Service to handle serialization and deserialization of storage metadata."""

    @staticmethod
    def to_dict(metadata: StorageMetadata) -> Dict[str, str]:
        """Converts StorageMetadata to a dictionary of strings for storage provider headers."""
        # Convert to dictionary, filtering out None values, and json serializing nested structures
        raw_dict = metadata.model_dump(exclude_none=True)
        str_dict = {}
        for key, value in raw_dict.items():
            if isinstance(value, dict) or isinstance(value, list):
                str_dict[key] = json.dumps(value)
            elif hasattr(value, 'isoformat'):
                str_dict[key] = value.isoformat()
            else:
                str_dict[key] = str(value)
        return str_dict

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> StorageMetadata:
        """Parses a dictionary back into a StorageMetadata object."""
        # Note: Depending on the provider, metadata keys might have prefixes (like x-amz-meta-).
        # The provider adapter should strip those before calling this.
        parsed_data = {}
        for key, value in data.items():
            if key == "extra":
                try:
                    parsed_data[key] = json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    parsed_data[key] = {}
            else:
                parsed_data[key] = value
                
        return StorageMetadata(**parsed_data)
