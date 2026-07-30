"""
Storage metrics collection.
"""

class StorageMetrics:
    """
    Service for collecting storage metrics.
    In a real implementation, this would integrate with Prometheus or StatsD.
    """
    
    def __init__(self):
        self.upload_count = 0
        self.download_count = 0
        self.delete_count = 0
        self.bytes_uploaded = 0
        
    def record_upload(self, size_bytes: int) -> None:
        """Records a successful upload."""
        self.upload_count += 1
        self.bytes_uploaded += size_bytes
        
    def record_download(self) -> None:
        """Records a successful download."""
        self.download_count += 1
        
    def record_delete(self) -> None:
        """Records a successful deletion."""
        self.delete_count += 1
        
    def get_metrics(self) -> dict:
        """Returns the current metrics."""
        return {
            "upload_count": self.upload_count,
            "download_count": self.download_count,
            "delete_count": self.delete_count,
            "bytes_uploaded": self.bytes_uploaded
        }
