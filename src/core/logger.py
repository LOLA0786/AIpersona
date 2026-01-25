"""
Logging System
Production-level logging with file rotation, error tracking, and debugging support

This module provides:
- Centralized logging configuration
- Multiple log handlers (console, file, error file)
- Log rotation to prevent disk space issues
- Contextual logging for debugging
- Error tracking with stack traces
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional
from .config import get_config


class Logger:
    """
    Production-level logger with multiple handlers

    Usage:
        from src.core.logger import get_logger

        logger = get_logger(__name__)
        logger.info("Generating personas")
        logger.error("Failed to load persona", exc_info=True)
    """

    _loggers = {}

    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Get or create a logger instance

        Args:
            name: Logger name (usually __name__)

        Returns:
            Configured logger instance
        """
        if name in cls._loggers:
            return cls._loggers[name]

        # Load configuration
        try:
            config = get_config()
            log_config = config.logging
            paths = config.paths
        except Exception:
            # Fallback to defaults if config fails
            log_config = type('obj', (object,), {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'handlers': {
                    'console': {'enabled': True, 'level': 'INFO'},
                    'file': {'enabled': True, 'level': 'DEBUG', 'filename': 'logs/aipersona.log', 'max_bytes': 10485760, 'backup_count': 5},
                    'error_file': {'enabled': True, 'level': 'ERROR', 'filename': 'logs/errors.log', 'max_bytes': 10485760, 'backup_count': 10}
                }
            })()
            paths = type('obj', (object,), {'logs': 'logs'})()

        # Create logger
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, log_config.level.upper(), logging.INFO))

        # Prevent duplicate handlers
        if logger.handlers:
            return logger

        # Create formatter
        formatter = logging.Formatter(log_config.format)

        # Console handler
        if log_config.handlers.get('console', {}).get('enabled', True):
            console_handler = logging.StreamHandler(sys.stdout)
            console_level = log_config.handlers.get('console', {}).get('level', 'INFO')
            console_handler.setLevel(getattr(logging, console_level.upper(), logging.INFO))
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        # Ensure log directory exists
        log_dir = Path(paths.logs)
        log_dir.mkdir(parents=True, exist_ok=True)

        # File handler (all logs)
        if log_config.handlers.get('file', {}).get('enabled', True):
            file_config = log_config.handlers['file']
            file_path = log_dir / Path(file_config.get('filename', 'aipersona.log')).name
            file_handler = RotatingFileHandler(
                file_path,
                maxBytes=file_config.get('max_bytes', 10485760),
                backupCount=file_config.get('backup_count', 5)
            )
            file_level = file_config.get('level', 'DEBUG')
            file_handler.setLevel(getattr(logging, file_level.upper(), logging.DEBUG))
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        # Error file handler (errors only)
        if log_config.handlers.get('error_file', {}).get('enabled', True):
            error_config = log_config.handlers['error_file']
            error_path = log_dir / Path(error_config.get('filename', 'errors.log')).name
            error_handler = RotatingFileHandler(
                error_path,
                maxBytes=error_config.get('max_bytes', 10485760),
                backupCount=error_config.get('backup_count', 10)
            )
            error_handler.setLevel(logging.ERROR)
            error_handler.setFormatter(formatter)
            logger.addHandler(error_handler)

        cls._loggers[name] = logger
        return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance

    Args:
        name: Logger name (use __name__ for automatic module naming)

    Returns:
        Configured logger

    Example:
        logger = get_logger(__name__)
        logger.info("Starting persona generation")
        logger.error("Failed", exc_info=True)
    """
    return Logger.get_logger(name)


class LogContext:
    """
    Context manager for logging with additional context

    Usage:
        with LogContext(logger, "persona_generation", persona_id="IN-PER-000123"):
            # Logs will include context
            logger.info("Generating persona")
    """

    def __init__(self, logger: logging.Logger, operation: str, **context):
        self.logger = logger
        self.operation = operation
        self.context = context
        self.old_factory = None

    def __enter__(self):
        # Add context to all log records
        self.old_factory = logging.getLogRecordFactory()

        def record_factory(*args, **kwargs):
            record = self.old_factory(*args, **kwargs)
            record.operation = self.operation
            for key, value in self.context.items():
                setattr(record, key, value)
            return record

        logging.setLogRecordFactory(record_factory)
        self.logger.info(f"Starting {self.operation}", extra=self.context)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.logger.error(
                f"Failed {self.operation}: {exc_val}",
                exc_info=True,
                extra=self.context
            )
        else:
            self.logger.info(f"Completed {self.operation}", extra=self.context)

        # Restore old factory
        if self.old_factory:
            logging.setLogRecordFactory(self.old_factory)

        return False  # Don't suppress exceptions
