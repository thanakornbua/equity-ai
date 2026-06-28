"""Admin diagnostics application service."""

from dataclasses import dataclass
from pathlib import Path

from equity_core.config import AppConfig
from equity_infra.sqlite import SQLiteMigrator


@dataclass(frozen=True, slots=True)
class DatabaseStatus:
    """Database migration status for admin diagnostics."""

    path: str
    current_version: str | None
    applied_versions: list[str]
    migrations_path: str


@dataclass(frozen=True, slots=True)
class ModelRuntimeStatus:
    """Configured model runtime status without initializing providers."""

    provider: str
    configured: bool
    details: dict[str, str | int | bool]


class AdminService:
    """Application service for local admin diagnostics."""

    def __init__(self, config: AppConfig) -> None:
        """Create an admin service from validated app configuration."""

        self.config = config

    def sanitized_config(self) -> dict[str, str | int]:
        """Return configuration values safe for API diagnostics."""

        return self.config.sanitized()

    def database_status(self) -> DatabaseStatus:
        """Return SQLite migration status for the configured database."""

        migrator = SQLiteMigrator(
            database_path=self.config.database_path,
            migrations_path=self.config.migrations_path,
        )
        return DatabaseStatus(
            path=str(self.config.database_path),
            current_version=migrator.current_version(),
            applied_versions=migrator.applied_versions(),
            migrations_path=str(self.config.migrations_path),
        )

    def model_status(self) -> ModelRuntimeStatus:
        """Return configured model runtime status without contacting a provider."""

        provider = self.config.model_provider
        details: dict[str, str | int | bool] = {"local_first": True}
        if provider == "llama_cpp":
            details["base_url"] = self.config.llamacpp_base_url
        if provider == "disabled":
            details["reason"] = "model runtime is disabled in configuration"
        return ModelRuntimeStatus(
            provider=provider,
            configured=provider != "disabled",
            details=details,
        )

    def storage_ready(self) -> bool:
        """Return whether the configured data root can be created and written."""

        data_root = Path(self.config.data_root)
        data_root.mkdir(parents=True, exist_ok=True)
        probe_path = data_root / ".equity-ai-write-probe"
        probe_path.write_text("ok", encoding="utf-8")
        probe_path.unlink()
        return True
