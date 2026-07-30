"""Alembic migration helpers."""

from __future__ import annotations

from alembic import command
from alembic.config import Config
import structlog

from app.database.exceptions import MigrationError

logger = structlog.get_logger(__name__)


def run_upgrade(config_path: str = "alembic.ini", revision: str = "head") -> None:
    """Run Alembic upgrade to the requested revision."""
    try:
        command.upgrade(Config(config_path), revision)
        logger.info("migration_upgrade_completed", revision=revision)
    except Exception as exc:
        logger.exception("migration_upgrade_failed", error=str(exc))
        raise MigrationError("failed to run database migrations", {"revision": revision}) from exc


def run_downgrade(config_path: str = "alembic.ini", revision: str = "-1") -> None:
    """Run Alembic downgrade to the requested revision."""
    try:
        command.downgrade(Config(config_path), revision)
        logger.info("migration_downgrade_completed", revision=revision)
    except Exception as exc:
        logger.exception("migration_downgrade_failed", error=str(exc))
        raise MigrationError("failed to downgrade database migrations", {"revision": revision}) from exc
