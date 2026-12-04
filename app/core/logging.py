"""Structured Logging Configuration (Production Hardening).

Provides JSON-formatted logs with rotation, configurable levels,
and request correlation IDs.
"""
import logging
import logging.handlers
import os
import sys
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from flask import request, g, has_request_context


class JSONFormatter(logging.Formatter):
    """Format log records as JSON for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Add request context if available
        if has_request_context():
            log_data["request_id"] = getattr(g, "request_id", None)
            log_data["method"] = request.method
            log_data["path"] = request.path
            log_data["remote_addr"] = request.remote_addr
            log_data["user_agent"] = request.headers.get("User-Agent")

        # Add extra fields
        extra = getattr(record, "extra", None)
        if extra:
            log_data.update(extra)

        # Add exception info
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, default=str)


class RequestIDFilter(logging.Filter):
    """Add request ID to log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if has_request_context():
            if not hasattr(g, "request_id"):
                g.request_id = str(uuid.uuid4())[:8]
            record.request_id = g.request_id
        else:
            record.request_id = "-"
        return True


def setup_logging(app) -> None:
    """Configure application logging."""
    log_level = app.config.get("LOG_LEVEL", "INFO").upper()
    log_file = app.config.get("LOG_FILE", "logs/aquapriority.log")
    max_bytes = app.config.get("LOG_MAX_BYTES", 10_485_760)
    backup_count = app.config.get("LOG_BACKUP_COUNT", 5)

    # Ensure log directory exists
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Clear existing handlers
    root_logger.handlers.clear()

    # Console handler (development)
    if app.config.get("FLASK_ENV") == "development":
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%H:%M:%S",
            )
        )
        console_handler.addFilter(RequestIDFilter())
        root_logger.addHandler(console_handler)

    # File handler with rotation (production)
    file_handler = logging.handlers.RotatingFileHandler(
        log_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(JSONFormatter())
    file_handler.addFilter(RequestIDFilter())
    root_logger.addHandler(file_handler)

    # Reduce noise from libraries
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)

    app.logger.info("Logging initialized", extra={"event": "logging_init"})


def log_request_start() -> None:
    """Log incoming request (call from before_request)."""
    if has_request_context():
        g.request_start_time = datetime.utcnow()
        g.request_id = str(uuid.uuid4())[:8]
        logging.getLogger("request").info(
            "Request started",
            extra={
                "event": "request_start",
                "method": request.method,
                "path": request.path,
                "remote_addr": request.remote_addr,
            },
        )


def log_request_end(response) -> None:
    """Log request completion (call from after_request)."""
    if has_request_context() and hasattr(g, "request_start_time"):
        duration_ms = (datetime.utcnow() - g.request_start_time).total_seconds() * 1000
        logging.getLogger("request").info(
            "Request completed",
            extra={
                "event": "request_end",
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "duration_ms": round(duration_ms, 2),
            },
        )
    return response