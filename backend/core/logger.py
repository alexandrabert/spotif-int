import logging
import os
import sys
from typing import ClassVar


class CustomFormatter(logging.Formatter):
    """Custom logging formatter with colors."""

    grey = "\x1b[38;20m"
    dark_grey = "\x1b[38;5;240m"
    blue = "\x1b[34;20m"
    green = "\x1b[32;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"

    # Format string with timestamp, logger name, level, and message
    # Format: 2024-01-01 10:00:00 - logger_name - INFO     - messag
    format_str = f"{dark_grey}%(asctime)s{reset} {{COLOR}}%(levelname)-8s{reset} - {blue}%(name)-14s{reset} - %(message)s"

    FORMATS: ClassVar = {
        logging.DEBUG: format_str.format(COLOR=grey),
        logging.INFO: format_str.format(COLOR=green),
        logging.WARNING: format_str.format(COLOR=yellow),
        logging.ERROR: format_str.format(COLOR=red),
        logging.CRITICAL: format_str.format(COLOR=bold_red),
    }

    def format(self, record: logging.LogRecord) -> str:
        log_fmt = self.FORMATS.get(record.levelno)
        # Apply the format with timestamp
        formatter = logging.Formatter(log_fmt, datefmt="%H:%M:%S")
        return formatter.format(record)


def setup_logging() -> None:
    """Configure standard logging with custom formatter."""
    # Create console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(CustomFormatter())

    # Configure root logger
    # Remove existing handlers to avoid duplicates
    root_logger = logging.getLogger()
    if root_logger.handlers:
        root_logger.handlers = []

    root_logger.addHandler(ch)
    # INFO par défaut (DEBUG écrit des dizaines de lignes par requête et ralentit le serveur).
    # Pour déboguer : LOG_LEVEL=DEBUG dans backend/.env
    root_logger.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())

    # Configure FastAPI and Uvicorn loggers to use the same custom formatter
    loggers = ["fastapi", "uvicorn", "uvicorn.access", "uvicorn.error"]
    for logger_name in loggers:
        logger = logging.getLogger(logger_name)
        logger.handlers = [ch]
        logger.propagate = False  # Prevent double logging

    logging.getLogger(__name__).debug("Logging is configured with custom formatter.")
