"""Configuration dependency provider for FastAPI routes."""

from equity_core.config import AppConfig, load_config


def get_config() -> AppConfig:
    """Return the validated application configuration."""

    return load_config()
