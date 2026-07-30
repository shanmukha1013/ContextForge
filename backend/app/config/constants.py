"""Central configuration constants for ContextForge."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

import structlog

logger = structlog.get_logger(__name__)

CONFIG_ENV_PREFIX = "CONTEXTFORGE_"
CONFIG_NESTED_DELIMITER = "__"
DEFAULT_ENV_FILE = ".env"

API_VERSION_V1 = "v1"
API_V1_PREFIX = "/api/v1"

REQUEST_ID_HEADER = "x-request-id"
PROCESS_TIME_HEADER = "x-process-time-ms"

DEFAULT_API_PORT = 8000
DEFAULT_HEALTH_TIMEOUT_SECONDS = 2.0
DEFAULT_GRACEFUL_SHUTDOWN_SECONDS = 30
DEFAULT_DATABASE_POOL_SIZE = 10
DEFAULT_DATABASE_MAX_OVERFLOW = 20
DEFAULT_RETRY_COUNT = 3
DEFAULT_BATCH_SIZE = 64

DEFAULT_MAX_UPLOAD_BYTES = 25 * 1024 * 1024
DEFAULT_CHUNK_SIZE_TOKENS = 650
DEFAULT_EMBEDDING_DIMENSION = 384
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

SUPPORTED_DOCUMENT_FORMATS = frozenset({".pdf", ".txt", ".md", ".docx", ".pptx", ".xlsx"})
SUPPORTED_CLOUD_PROVIDERS = frozenset({"aws", "azure", "gcp"})
DEFAULT_STORAGE_PATH = Path("/tmp/contextforge")

DEPRECATED_ENV_VARS = {
    "CONTEXTFORGE_APP_NAME": "CONTEXTFORGE_APPLICATION__NAME",
    "CONTEXTFORGE_DEBUG": "CONTEXTFORGE_APPLICATION__DEBUG",
    "CONTEXTFORGE_LOG_LEVEL": "CONTEXTFORGE_LOGGING__LEVEL",
    "CONTEXTFORGE_API_V1_PREFIX": "CONTEXTFORGE_API__V1_PREFIX",
    "CONTEXTFORGE_POSTGRES_DSN": "CONTEXTFORGE_DATABASE__DSN",
    "CONTEXTFORGE_REDIS_URL": "CONTEXTFORGE_REDIS__URL",
    "CONTEXTFORGE_QDRANT_URL": "CONTEXTFORGE_QDRANT__URL",
}


class EnvironmentName(StrEnum):
    """Supported runtime environment profiles."""

    LOCAL = "local"
    DEVELOPMENT = "development"
    TESTING = "testing"
    DOCKER = "docker"
    STAGING = "staging"
    PRODUCTION = "production"
    KUBERNETES = "kubernetes"


class LogFormat(StrEnum):
    """Supported structured log encodings."""

    JSON = "json"
    CONSOLE = "console"


class SecretProvider(StrEnum):
    """Supported secret provider profiles."""

    ENV = "env"
    DOCKER = "docker"
    VAULT = "vault"
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"


logger.debug("configuration_constants_loaded")
