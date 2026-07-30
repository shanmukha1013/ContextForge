"""Database infrastructure package."""

from __future__ import annotations

import structlog

from app.database.base import Base
from app.database.engine import DatabaseEngineManager
from app.database.lifecycle import DatabaseLifecycle
from app.database.session import create_session_factory, session_scope
from app.database.transaction import TransactionManager

logger = structlog.get_logger(__name__)

__all__ = [
    "Base",
    "DatabaseEngineManager",
    "DatabaseLifecycle",
    "TransactionManager",
    "create_session_factory",
    "logger",
    "session_scope",
]
