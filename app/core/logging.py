"""Structured logging helpers."""

import json
import logging
from typing import Any

from app.core.config import settings


_LOGGING_CONFIGURED = False


def configure_logging() -> None:
    """Configure root logging once for the application process."""
    global _LOGGING_CONFIGURED
    if _LOGGING_CONFIGURED:
        return

    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(message)s",
    )
    _LOGGING_CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return configured logger by name."""
    configure_logging()
    return logging.getLogger(name)


def log_event(logger: logging.Logger, level: int, event: str, **fields: Any) -> None:
    """Emit one JSON-formatted log line with event metadata."""
    payload: dict[str, Any] = {"event": event, **fields}
    logger.log(level, json.dumps(payload, default=str, sort_keys=True))
