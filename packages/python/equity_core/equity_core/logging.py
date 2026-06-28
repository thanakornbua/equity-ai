"""Structured logging setup for Equity-AI processes."""

import sys

from loguru import logger

from equity_core.config import AppConfig


def configure_logging(config: AppConfig, service_name: str) -> None:
    """Configure Loguru with structured records and a stable service field."""

    logger.remove()
    logger.configure(extra={"service": service_name})
    logger.add(
        sys.stderr,
        level=config.log_level,
        serialize=True,
        backtrace=config.environment != "production",
        diagnose=config.environment != "production",
    )
