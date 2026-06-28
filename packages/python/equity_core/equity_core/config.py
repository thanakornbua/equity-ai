"""Typed application configuration for Equity-AI services."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

EnvironmentName = Literal["development", "test", "production"]
AuthMode = Literal["disabled", "local_password", "token", "reverse_proxy"]
ModelProvider = Literal["disabled", "mlx_lm", "llama_cpp", "openai_compatible"]
LogLevel = Literal["TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"]


class AppConfig(BaseSettings):
    """Validated runtime configuration shared by API, worker, and CLI processes."""

    model_config = SettingsConfigDict(
        env_prefix="EQUITY_AI_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: EnvironmentName = "development"
    log_level: LogLevel = "INFO"
    auth_mode: AuthMode = "disabled"
    bind_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    data_root: Path = Path("data")
    database_path: Path = Path("data/equity-ai.sqlite3")
    migrations_path: Path = Path("migrations/sqlite")
    sec_user_agent: str = Field(
        default="Equity-AI local research contact@example.com",
        min_length=12,
    )
    model_provider: ModelProvider = "disabled"
    llamacpp_base_url: str = "http://model:8080"

    @field_validator("bind_host")
    @classmethod
    def validate_bind_host(cls, value: str) -> str:
        """Reject empty bind hosts before service startup."""

        stripped = value.strip()
        if not stripped:
            raise ValueError("bind host must not be empty")
        return stripped

    @field_validator("data_root", "database_path", "migrations_path")
    @classmethod
    def normalize_path(cls, value: Path) -> Path:
        """Normalize configured paths without requiring them to exist yet."""

        return Path(value).expanduser()

    @model_validator(mode="after")
    def validate_safe_auth_mode(self) -> "AppConfig":
        """Prevent unauthenticated production services from binding beyond loopback."""

        loopback_hosts = {"127.0.0.1", "localhost", "::1"}
        if (
            self.environment == "production"
            and self.auth_mode == "disabled"
            and self.bind_host not in loopback_hosts
        ):
            raise ValueError("production services cannot disable auth on a non-loopback host")
        return self

    @property
    def database_url(self) -> str:
        """Return the SQLAlchemy-compatible SQLite URL for the configured database file."""

        return f"sqlite:///{self.database_path}"

    def sanitized(self) -> dict[str, str | int]:
        """Return configuration values safe for admin diagnostics."""

        return {
            "environment": self.environment,
            "log_level": self.log_level,
            "auth_mode": self.auth_mode,
            "bind_host": self.bind_host,
            "api_port": self.api_port,
            "data_root": str(self.data_root),
            "database_path": str(self.database_path),
            "migrations_path": str(self.migrations_path),
            "model_provider": self.model_provider,
            "llamacpp_base_url": self.llamacpp_base_url,
        }


@lru_cache
def load_config() -> AppConfig:
    """Load and cache validated application configuration."""

    return AppConfig()
