"""Utility functions for configuration parsing, normalization, and redaction."""

from __future__ import annotations

import os
from pathlib import Path
import re
from typing import Any

from pydantic import SecretStr
import structlog

from app.config.exceptions import InvalidConfiguration

logger = structlog.get_logger(__name__)

_BYTE_SIZE_PATTERN = re.compile(r"^(?P<value>\d+)(?P<unit>b|kb|mb|gb|tb)?$", re.IGNORECASE)
_DURATION_PATTERN = re.compile(r"^(?P<value>\d+)(?P<unit>ms|s|m|h)?$", re.IGNORECASE)
_SECRET_KEYS = ("password", "secret", "token", "key", "credential")


def parse_bool(value: str | bool | None, default: bool = False) -> bool:
    """Parse common boolean environment formats."""
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y", "on"}:
        return True
    if normalized in {"0", "false", "no", "n", "off"}:
        return False
    raise InvalidConfiguration("invalid boolean value", {"value": value})


def normalize_path(value: str | Path) -> Path:
    """Normalize a filesystem path without requiring it to exist."""
    path = Path(value).expanduser()
    normalized = path if path.is_absolute() else Path.cwd() / path
    logger.debug("path_normalized", path=str(normalized))
    return normalized


def parse_duration_seconds(value: str | int | float) -> float:
    """Parse durations such as 500ms, 30s, 5m, or 1h into seconds."""
    if isinstance(value, int | float):
        if value < 0:
            raise InvalidConfiguration("duration cannot be negative", {"value": value})
        return float(value)
    match = _DURATION_PATTERN.match(value.strip())
    if not match:
        raise InvalidConfiguration("invalid duration", {"value": value})
    amount = int(match.group("value"))
    unit = (match.group("unit") or "s").lower()
    multipliers = {"ms": 0.001, "s": 1, "m": 60, "h": 3600}
    return amount * multipliers[unit]


def parse_byte_size(value: str | int) -> int:
    """Parse byte sizes such as 1024, 25mb, or 1gb into bytes."""
    if isinstance(value, int):
        if value < 0:
            raise InvalidConfiguration("byte size cannot be negative", {"value": value})
        return value
    match = _BYTE_SIZE_PATTERN.match(value.strip())
    if not match:
        raise InvalidConfiguration("invalid byte size", {"value": value})
    amount = int(match.group("value"))
    unit = (match.group("unit") or "b").lower()
    multipliers = {"b": 1, "kb": 1024, "mb": 1024**2, "gb": 1024**3, "tb": 1024**4}
    return amount * multipliers[unit]


def mask_secret(value: Any) -> Any:
    """Mask secret values for summaries and logs."""
    if value is None:
        return None
    if isinstance(value, SecretStr):
        return "***" if value.get_secret_value() else None
    if isinstance(value, str):
        return "***" if value else None
    return "***"


def redact_mapping(values: dict[str, Any]) -> dict[str, Any]:
    """Return a mapping with likely secret fields redacted."""
    redacted: dict[str, Any] = {}
    for key, value in values.items():
        if any(secret_key in key.lower() for secret_key in _SECRET_KEYS):
            redacted[key] = mask_secret(value)
        elif isinstance(value, dict):
            redacted[key] = redact_mapping(value)
        else:
            redacted[key] = value
    return redacted


def env_value(name: str) -> str | None:
    """Return an environment variable value while logging only its presence."""
    value = os.getenv(name)
    logger.debug("environment_variable_checked", name=name, present=value is not None)
    return value


def humanize_bool(value: bool) -> str:
    """Render a boolean as Enabled or Disabled."""
    return "Enabled" if value else "Disabled"
