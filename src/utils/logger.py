"""
Logging configuration using loguru
"""

import sys
from pathlib import Path
from loguru import logger
from .config import config


def setup_logger():
    """
    Configure loguru logger with file and console output.
    """
    # Remove default handler
    logger.remove()

    # Create logs directory if it doesn't exist
    log_file_path = Path(config.log_file)
    log_file_path.parent.mkdir(parents=True, exist_ok=True)

    # Console handler with color
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=config.log_level,
        colorize=True,
    )

    # File handler with rotation
    logger.add(
        config.log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=config.log_level,
        rotation="100 MB",  # Rotate when file reaches 100MB
        retention="30 days",  # Keep logs for 30 days
        compression="zip",  # Compress rotated logs
    )

    logger.info(f"Logger initialized - Level: {config.log_level}")
    logger.info(f"Log file: {config.log_file}")

    return logger
