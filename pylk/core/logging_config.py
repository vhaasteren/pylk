"""Centralized Loguru logging configuration for Pylk application."""

import sys
from pathlib import Path

from loguru import logger


def configure_logging(debug: bool = False) -> None:
    """
    Configure Loguru logging for the Pylk application.

    Args:
        debug: If True, enable DEBUG level logging. If False, use INFO level.
    """
    # Remove default handler
    logger.remove()

    # Determine log level
    log_level = "DEBUG" if debug else "INFO"

    # Console handler with colorized output
    logger.add(
        sys.stdout,
        level=log_level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True,
        filter=lambda record: record["level"].name in ["DEBUG", "INFO", "WARNING", "ERROR"],
    )

    # File handler with rotation
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logger.add(
        log_dir / "pylk.log",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="10 MB",
        retention="1 week",
        compression="zip",
        filter=lambda record: record["level"].name in ["DEBUG", "INFO", "WARNING", "ERROR"],
    )

    # Log configuration
    logger.info(f"Logging configured - Level: {log_level}, Debug mode: {debug}")


def get_logger(name: str = None):
    """
    Get a logger instance for a specific module.

    Args:
        name: Module name (usually __name__)

    Returns:
        Logger instance
    """
    if name:
        return logger.bind(name=name)
    return logger
