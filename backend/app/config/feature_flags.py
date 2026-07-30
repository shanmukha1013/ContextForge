"""Feature flag access helpers."""

from __future__ import annotations

from typing import Literal

import structlog

from app.config.base import FeatureFlagSettings
from app.config.settings import get_settings

logger = structlog.get_logger(__name__)

FeatureFlagName = Literal[
    "enable_reranking",
    "enable_query_rewrite",
    "enable_streaming",
    "enable_caching",
    "enable_gpu",
    "enable_telemetry",
    "enable_metrics",
    "enable_admin_panel",
    "enable_chat_history",
    "enable_hybrid_search",
    "enable_auth",
]


def get_feature_flags() -> FeatureFlagSettings:
    """Return typed feature flag settings."""
    flags = get_settings().feature_flags
    logger.debug("feature_flags_requested", enabled=flags.enabled_flags())
    return flags


def is_enabled(name: FeatureFlagName) -> bool:
    """Return whether a feature flag is enabled."""
    enabled = bool(getattr(get_feature_flags(), name))
    logger.debug("feature_flag_checked", name=name, enabled=enabled)
    return enabled
