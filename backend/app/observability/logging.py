"""
Structured JSON logging configuration with correlation IDs.
"""
import sys
import logging
import structlog
from pythonjsonlogger import jsonlogger
from typing import Any, Dict


def add_correlation_id(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add correlation ID from contextvars if available."""
    import contextvars
    correlation_id = getattr(add_correlation_id, "_correlation_id_var", None)
    if correlation_id:
        cid = correlation_id.get()
        if cid:
            event_dict["correlation_id"] = cid
    return event_dict


def setup_logging(level: str = "INFO", json_logs: bool = True) -> None:
    """
    Configure structlog with JSON output and correlation IDs.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR)
        json_logs: If True, output JSON; if False, output human-readable console format
    """
    # Create correlation ID contextvar
    correlation_id_var = contextvars.ContextVar("correlation_id", default=None)
    add_correlation_id._correlation_id_var = correlation_id_var
    
    # Shared processors
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        add_correlation_id,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    
    if json_logs:
        # JSON formatter for production
        formatter = jsonlogger.JsonFormatter(
            "%(timestamp)s %(level)s %(logger)s %(message)s %(correlation_id)s",
            timestamp=True,
        )
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(formatter)
        
        structlog.configure(
            processors=shared_processors + [
                structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
            ],
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
        
        # Configure stdlib logging
        root_logger = logging.getLogger()
        root_logger.handlers = [handler]
        root_logger.setLevel(getattr(logging, level.upper()))
    else:
        # Console formatter for development
        structlog.configure(
            processors=shared_processors + [
                structlog.dev.ConsoleRenderer(colors=True),
            ],
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
        
        # Configure stdlib logging
        root_logger = logging.getLogger()
        root_logger.handlers = [logging.StreamHandler(sys.stdout)]
        root_logger.setLevel(getattr(logging, level.upper()))
    
    # Reduce noise from verbose libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("asyncpg").setLevel(logging.WARNING)
    logging.getLogger("pynetdicom").setLevel(logging.WARNING)


def get_logger(name: str = None) -> structlog.BoundLogger:
    """Get a structlog logger instance."""
    return structlog.get_logger(name)


def set_correlation_id(correlation_id: str) -> None:
    """Set correlation ID for current context."""
    import contextvars
    correlation_id_var = contextvars.ContextVar("correlation_id", default=None)
    correlation_id_var.set(correlation_id)


def get_correlation_id() -> str | None:
    """Get current correlation ID from context."""
    import contextvars
    correlation_id_var = contextvars.ContextVar("correlation_id", default=None)
    return correlation_id_var.get()


# Import contextvars after function definitions to avoid circular import issues
import contextvars