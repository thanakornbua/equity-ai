"""Unit tests for foundational configuration behavior."""

import pytest
from equity_core.config import AppConfig
from pydantic import ValidationError


def test_config_exposes_sqlite_database_url() -> None:
    """The config object exposes a SQLAlchemy-compatible SQLite URL."""

    config = AppConfig(database_path="data/test.sqlite3")

    assert config.database_url == "sqlite:///data/test.sqlite3"


def test_sanitized_config_excludes_sec_user_agent() -> None:
    """Sanitized config avoids exposing operational identity fields."""

    config = AppConfig(sec_user_agent="Equity-AI test identity@example.com")

    assert "sec_user_agent" not in config.sanitized()


def test_production_rejects_disabled_auth_on_public_host() -> None:
    """Production cannot run unauthenticated on a non-loopback host."""

    public_host = ".".join(["0", "0", "0", "0"])

    with pytest.raises(ValidationError):
        AppConfig(environment="production", auth_mode="disabled", bind_host=public_host)
