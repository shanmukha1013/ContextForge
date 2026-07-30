"""Runtime configuration summary generation."""

from __future__ import annotations

from dataclasses import dataclass

import structlog

from app.config.settings import Settings
from app.config.utils import humanize_bool

logger = structlog.get_logger(__name__)


@dataclass(frozen=True, slots=True)
class ConfigurationSummary:
    """Human-readable runtime configuration summary."""

    environment: str
    api_port: int
    database: str
    redis: str
    qdrant: str
    llm_provider: str
    telemetry: str
    streaming: str
    gpu: str

    def as_dict(self) -> dict[str, str | int]:
        """Return the summary as a serializable dictionary."""
        return {
            "environment": self.environment,
            "api_port": self.api_port,
            "database": self.database,
            "redis": self.redis,
            "qdrant": self.qdrant,
            "llm_provider": self.llm_provider,
            "telemetry": self.telemetry,
            "streaming": self.streaming,
            "gpu": self.gpu,
        }

    def render(self) -> str:
        """Render a startup summary block."""
        lines = [
            "=" * 52,
            "ContextForge Configuration",
            f"Environment : {self.environment.title()}",
            f"API Port    : {self.api_port}",
            f"Database    : {self.database}",
            f"Redis       : {self.redis}",
            f"Qdrant      : {self.qdrant}",
            f"LLM Provider: {self.llm_provider}",
            f"Telemetry   : {self.telemetry}",
            f"Streaming   : {self.streaming}",
            f"GPU         : {self.gpu}",
            "=" * 52,
        ]
        return "\n".join(lines)


def configuration_summary(settings: Settings) -> ConfigurationSummary:
    """Build a runtime configuration summary."""
    summary = ConfigurationSummary(
        environment=settings.environment,
        api_port=settings.api.port,
        database=settings.database.provider.upper(),
        redis=humanize_bool(settings.redis.enabled),
        qdrant=humanize_bool(settings.qdrant.enabled),
        llm_provider=settings.llm.provider,
        telemetry=humanize_bool(settings.telemetry.enabled),
        streaming=humanize_bool(settings.feature_flags.enable_streaming),
        gpu=humanize_bool(settings.feature_flags.enable_gpu),
    )
    logger.debug("configuration_summary_created")
    return summary
