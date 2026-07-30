"""Strongly typed configuration objects for ContextForge."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, SecretStr, field_validator
import structlog

from app.config.constants import (
    API_V1_PREFIX,
    DEFAULT_API_PORT,
    DEFAULT_BATCH_SIZE,
    DEFAULT_CHUNK_SIZE_TOKENS,
    DEFAULT_DATABASE_MAX_OVERFLOW,
    DEFAULT_DATABASE_POOL_SIZE,
    DEFAULT_EMBEDDING_DIMENSION,
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_GRACEFUL_SHUTDOWN_SECONDS,
    DEFAULT_HEALTH_TIMEOUT_SECONDS,
    DEFAULT_MAX_UPLOAD_BYTES,
    DEFAULT_RETRY_COUNT,
    DEFAULT_STORAGE_PATH,
    EnvironmentName,
    LogFormat,
    REQUEST_ID_HEADER,
    SecretProvider,
)
from app.config.utils import normalize_path

logger = structlog.get_logger(__name__)


def _none_if_blank(value: object) -> object | None:
    """Normalize blank environment values to None for optional settings."""
    if isinstance(value, str) and value.strip() == "":
        return None
    return value


class StrictConfigModel(BaseModel):
    """Base model for all configuration sections."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True, use_enum_values=True)


class ApplicationSettings(StrictConfigModel):
    """Application identity and environment settings."""

    name: str = Field(default="ContextForge", description="Human-readable service name.")
    environment: EnvironmentName = Field(
        default=EnvironmentName.LOCAL,
        description="Active deployment environment profile.",
    )
    debug: bool = Field(default=False, description="Enable debug behavior for local development.")
    version: str = Field(default="0.1.0", description="Application version exposed in metadata.")

    @property
    def is_production(self) -> bool:
        """Return whether the current environment is production."""
        return self.environment == EnvironmentName.PRODUCTION


class APISettings(StrictConfigModel):
    """HTTP API and middleware settings."""

    host: str = Field(default="0.0.0.0", description="API bind host.")
    port: int = Field(default=DEFAULT_API_PORT, ge=1, le=65535, description="API bind port.")
    v1_prefix: str = Field(default=API_V1_PREFIX, description="Version 1 API URL prefix.")
    docs_url: str | None = Field(default="/docs", description="OpenAPI docs URL.")
    redoc_url: str | None = Field(default="/redoc", description="ReDoc URL.")
    openapi_url: str | None = Field(default="/openapi.json", description="OpenAPI JSON URL.")
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000"],
        description="Allowed CORS origins.",
    )
    trusted_hosts: list[str] = Field(
        default_factory=lambda: ["localhost", "127.0.0.1", "testserver", "api"],
        description="Allowed host headers.",
    )
    request_id_header: str = Field(default=REQUEST_ID_HEADER, description="Request ID header name.")
    process_time_header: str = Field(
        default="x-process-time-ms",
        description="Processing time response header name.",
    )
    gzip_minimum_size: int = Field(default=1024, ge=0, description="Minimum gzip body size.")

    @field_validator("v1_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        """Validate API prefix formatting."""
        if not value.startswith("/"):
            raise ValueError("API prefix must start with '/'")
        return value.rstrip("/")


class DatabaseSettings(StrictConfigModel):
    """PostgreSQL connection and pool settings."""

    provider: Literal["postgresql"] = Field(default="postgresql", description="Database provider.")
    dsn: str | None = Field(default=None, description="Full SQLAlchemy database DSN.")
    host: str = Field(default="postgres", description="Database hostname.")
    port: int = Field(default=5432, ge=1, le=65535, description="Database port.")
    name: str = Field(default="contextforge", min_length=1, description="Database name.")
    username: str = Field(default="contextforge", min_length=1, description="Database username.")
    password: SecretStr | None = Field(default=None, description="Database password secret.")
    pool_size: int = Field(default=DEFAULT_DATABASE_POOL_SIZE, ge=1, description="Pool size.")
    max_overflow: int = Field(default=DEFAULT_DATABASE_MAX_OVERFLOW, ge=0, description="Pool overflow.")
    pool_timeout_seconds: int = Field(default=30, ge=1, le=300, description="Pool timeout.")
    pool_recycle_seconds: int = Field(default=1800, ge=60, le=86400, description="Pool recycle age.")
    echo_sql: bool = Field(default=False, description="Enable SQLAlchemy SQL echo logging.")
    slow_query_ms: int = Field(default=500, ge=1, description="Slow query logging threshold.")

    @field_validator("dsn", "password", mode="before")
    @classmethod
    def blank_database_optional_values(cls, value: object) -> object | None:
        """Normalize blank optional database values."""
        return _none_if_blank(value)

    @property
    def async_dsn(self) -> str:
        """Return an async SQLAlchemy DSN."""
        if self.dsn:
            return self.dsn
        password = self.password.get_secret_value() if self.password else ""
        credential = f"{self.username}:{password}" if password else self.username
        return f"postgresql+asyncpg://{credential}@{self.host}:{self.port}/{self.name}"

    @property
    def sync_dsn(self) -> str:
        """Return a synchronous SQLAlchemy DSN for Alembic."""
        return self.async_dsn.replace("+asyncpg", "+psycopg")


class RedisSettings(StrictConfigModel):
    """Redis cache settings."""

    enabled: bool = Field(default=True, description="Enable Redis infrastructure.")
    url: str = Field(default="redis://redis:6379/0", description="Redis connection URL.")
    host: str = Field(default="redis", description="Redis hostname.")
    port: int = Field(default=6379, ge=1, le=65535, description="Redis port.")
    database: int = Field(default=0, ge=0, description="Redis logical database.")
    socket_timeout_seconds: float = Field(default=5.0, gt=0, le=120, description="Socket timeout.")


class QdrantSettings(StrictConfigModel):
    """Qdrant vector store infrastructure settings."""

    enabled: bool = Field(default=True, description="Enable Qdrant infrastructure.")
    url: str = Field(default="http://qdrant:6333", description="Qdrant REST URL.")
    grpc_port: int = Field(default=6334, ge=1, le=65535, description="Qdrant gRPC port.")
    storage_path: Path = Field(default=Path("/qdrant/storage"), description="Qdrant storage path.")


class StorageSettings(StrictConfigModel):
    """Filesystem and future object storage settings."""

    provider: Literal["local", "s3", "azure_blob", "gcs"] = Field(
        default="local",
        description="Storage provider.",
    )
    base_path: Path = Field(default=DEFAULT_STORAGE_PATH, description="Local storage root.")
    max_upload_bytes: int = Field(
        default=DEFAULT_MAX_UPLOAD_BYTES,
        gt=0,
        description="Maximum upload size for future ingestion.",
    )
    create_directories: bool = Field(default=True, description="Create local directories at startup.")

    @field_validator("base_path")
    @classmethod
    def validate_base_path(cls, value: Path) -> Path:
        """Normalize the storage base path."""
        return normalize_path(value)


class LoggingSettings(StrictConfigModel):
    """Structured logging settings."""

    level: str = Field(default="INFO", description="Log level.")
    format: LogFormat = Field(default=LogFormat.JSON, description="Log encoding.")
    include_request_id: bool = Field(default=True, description="Include request IDs in logs.")

    @field_validator("level")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        """Normalize and validate log levels."""
        normalized = value.upper()
        if normalized not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("unsupported log level")
        return normalized


class SecuritySettings(StrictConfigModel):
    """Security configuration and future secret provider settings."""

    secret_provider: SecretProvider = Field(default=SecretProvider.ENV, description="Secret provider.")
    secret_key: SecretStr | None = Field(default=None, description="Application secret key.")
    allowed_secret_file_dir: Path | None = Field(
        default=None,
        description="Directory for future Docker/Kubernetes file-mounted secrets.",
    )
    vault_url: AnyHttpUrl | None = Field(default=None, description="Future Vault base URL.")

    @field_validator("secret_key", "allowed_secret_file_dir", "vault_url", mode="before")
    @classmethod
    def blank_security_optional_values(cls, value: object) -> object | None:
        """Normalize blank optional security values."""
        return _none_if_blank(value)


class TelemetrySettings(StrictConfigModel):
    """Telemetry and metrics settings."""

    enabled: bool = Field(default=True, description="Enable telemetry hooks.")
    metrics_enabled: bool = Field(default=True, description="Enable metrics endpoints/export.")
    service_name: str = Field(default="contextforge-api", description="Telemetry service name.")
    otlp_endpoint: AnyHttpUrl | None = Field(default=None, description="OTLP exporter endpoint.")

    @field_validator("otlp_endpoint", mode="before")
    @classmethod
    def blank_telemetry_optional_values(cls, value: object) -> object | None:
        """Normalize blank optional telemetry values."""
        return _none_if_blank(value)


class WorkerSettings(StrictConfigModel):
    """Future background worker settings."""

    enabled: bool = Field(default=False, description="Enable worker process settings.")
    concurrency: int = Field(default=4, ge=1, le=256, description="Worker concurrency.")
    batch_size: int = Field(default=DEFAULT_BATCH_SIZE, ge=1, le=10000, description="Worker batch size.")
    retry_count: int = Field(default=DEFAULT_RETRY_COUNT, ge=0, le=20, description="Retry count.")


class LLMSettings(StrictConfigModel):
    """Future LLM provider settings."""

    provider: Literal["none", "ollama", "openai_compatible", "azure_openai"] = Field(
        default="none",
        description="Future LLM provider.",
    )
    model_name: str = Field(default="llama3.1", description="Future chat model name.")
    base_url: AnyHttpUrl | None = Field(default=None, description="Future provider base URL.")
    api_key: SecretStr | None = Field(default=None, description="Future provider API key.")
    timeout_seconds: float = Field(default=60.0, gt=0, le=600, description="Provider timeout.")

    @field_validator("base_url", "api_key", mode="before")
    @classmethod
    def blank_llm_optional_values(cls, value: object) -> object | None:
        """Normalize blank optional LLM values."""
        return _none_if_blank(value)


class EmbeddingSettings(StrictConfigModel):
    """Future embedding provider settings."""

    provider: Literal["none", "sentence_transformers", "openai_compatible"] = Field(
        default="none",
        description="Future embedding provider.",
    )
    model_name: str = Field(default=DEFAULT_EMBEDDING_MODEL, description="Future embedding model.")
    dimension: int = Field(default=DEFAULT_EMBEDDING_DIMENSION, gt=0, le=8192, description="Vector dimension.")
    batch_size: int = Field(default=DEFAULT_BATCH_SIZE, ge=1, le=10000, description="Embedding batch size.")


class FutureAuthenticationSettings(StrictConfigModel):
    """Future authentication provider settings."""

    enabled: bool = Field(default=False, description="Enable future authentication.")
    provider: Literal["none", "jwt", "oidc", "saml", "entra_id"] = Field(
        default="none",
        description="Authentication provider.",
    )
    issuer: str | None = Field(default=None, description="Token issuer.")
    audience: str | None = Field(default=None, description="Token audience.")
    jwks_url: AnyHttpUrl | None = Field(default=None, description="JWKS endpoint.")

    @field_validator("issuer", "audience", "jwks_url", mode="before")
    @classmethod
    def blank_auth_optional_values(cls, value: object) -> object | None:
        """Normalize blank optional authentication values."""
        return _none_if_blank(value)


class EvaluationSettings(StrictConfigModel):
    """Future evaluation and experiment tracking settings."""

    enabled: bool = Field(default=False, description="Enable evaluation subsystem.")
    provider: Literal["none", "mlflow"] = Field(default="none", description="Evaluation provider.")
    mlflow_tracking_uri: str = Field(default="file:/tmp/contextforge/mlruns", description="MLflow URI.")
    experiment_name: str = Field(default="contextforge-rag-evaluation", description="Experiment name.")


class FeatureFlagSettings(StrictConfigModel):
    """Feature flags controlling optional platform capabilities."""

    enable_reranking: bool = Field(default=False, description="Enable future reranking.")
    enable_query_rewrite: bool = Field(default=False, description="Enable future query rewriting.")
    enable_streaming: bool = Field(default=True, description="Enable streaming responses.")
    enable_caching: bool = Field(default=True, description="Enable cache integrations.")
    enable_gpu: bool = Field(default=False, description="Enable GPU-backed workloads.")
    enable_telemetry: bool = Field(default=True, description="Enable telemetry instrumentation.")
    enable_metrics: bool = Field(default=True, description="Enable metrics export.")
    enable_admin_panel: bool = Field(default=False, description="Enable future admin panel.")
    enable_chat_history: bool = Field(default=False, description="Enable future chat history.")
    enable_hybrid_search: bool = Field(default=False, description="Enable future hybrid search.")
    enable_auth: bool = Field(default=False, description="Enable future authentication.")

    def enabled_flags(self) -> list[str]:
        """Return enabled feature flag names."""
        return [key for key, value in self.model_dump().items() if bool(value)]


class RuntimeSettings(StrictConfigModel):
    """Runtime lifecycle and health settings."""

    health_timeout_seconds: float = Field(
        default=DEFAULT_HEALTH_TIMEOUT_SECONDS,
        gt=0,
        le=60,
        description="Per-component health check timeout.",
    )
    graceful_shutdown_seconds: int = Field(
        default=DEFAULT_GRACEFUL_SHUTDOWN_SECONDS,
        ge=1,
        le=300,
        description="Graceful shutdown timeout.",
    )


class ContextForgeSettings(StrictConfigModel):
    """Root composed configuration object."""

    application: ApplicationSettings = Field(default_factory=ApplicationSettings)
    api: APISettings = Field(default_factory=APISettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    qdrant: QdrantSettings = Field(default_factory=QdrantSettings)
    storage: StorageSettings = Field(default_factory=StorageSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    telemetry: TelemetrySettings = Field(default_factory=TelemetrySettings)
    worker: WorkerSettings = Field(default_factory=WorkerSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    embedding: EmbeddingSettings = Field(default_factory=EmbeddingSettings)
    authentication: FutureAuthenticationSettings = Field(default_factory=FutureAuthenticationSettings)
    evaluation: EvaluationSettings = Field(default_factory=EvaluationSettings)
    feature_flags: FeatureFlagSettings = Field(default_factory=FeatureFlagSettings)
    runtime: RuntimeSettings = Field(default_factory=RuntimeSettings)

    @property
    def app_name(self) -> str:
        """Compatibility alias for the application name."""
        return self.application.name

    @property
    def environment(self) -> str:
        """Compatibility alias for the environment."""
        return str(self.application.environment)

    @property
    def debug(self) -> bool:
        """Compatibility alias for debug mode."""
        return self.application.debug

    @property
    def log_level(self) -> str:
        """Compatibility alias for the log level."""
        return self.logging.level

    @property
    def api_v1_prefix(self) -> str:
        """Compatibility alias for the API prefix."""
        return self.api.v1_prefix

    @property
    def docs_url(self) -> str | None:
        """Compatibility alias for the docs URL."""
        return self.api.docs_url

    @property
    def redoc_url(self) -> str | None:
        """Compatibility alias for the ReDoc URL."""
        return self.api.redoc_url

    @property
    def openapi_url(self) -> str | None:
        """Compatibility alias for the OpenAPI URL."""
        return self.api.openapi_url

    @property
    def cors_origins(self) -> list[str]:
        """Compatibility alias for CORS origins."""
        return self.api.cors_origins

    @property
    def trusted_hosts(self) -> list[str]:
        """Compatibility alias for trusted hosts."""
        return self.api.trusted_hosts

    @property
    def request_id_header(self) -> str:
        """Compatibility alias for request ID header."""
        return self.api.request_id_header

    @property
    def process_time_header(self) -> str:
        """Compatibility alias for process time header."""
        return self.api.process_time_header

    @property
    def gzip_minimum_size(self) -> int:
        """Compatibility alias for gzip minimum size."""
        return self.api.gzip_minimum_size

    @property
    def postgres_dsn(self) -> str:
        """Compatibility alias for PostgreSQL DSN."""
        return self.database.async_dsn

    @property
    def postgres_pool_size(self) -> int:
        """Compatibility alias for PostgreSQL pool size."""
        return self.database.pool_size

    @property
    def postgres_max_overflow(self) -> int:
        """Compatibility alias for PostgreSQL max overflow."""
        return self.database.max_overflow

    @property
    def postgres_pool_timeout_seconds(self) -> int:
        """Compatibility alias for PostgreSQL pool timeout."""
        return self.database.pool_timeout_seconds

    @property
    def redis_url(self) -> str:
        """Compatibility alias for Redis URL."""
        return self.redis.url

    @property
    def qdrant_url(self) -> str:
        """Compatibility alias for Qdrant URL."""
        return self.qdrant.url

    @property
    def health_timeout_seconds(self) -> float:
        """Compatibility alias for health timeout."""
        return self.runtime.health_timeout_seconds

    @property
    def graceful_shutdown_seconds(self) -> int:
        """Compatibility alias for graceful shutdown timeout."""
        return self.runtime.graceful_shutdown_seconds

    @property
    def is_production(self) -> bool:
        """Return whether this configuration targets production."""
        return self.application.is_production


logger.debug("configuration_models_loaded")
