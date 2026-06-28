"""Operational CLI for Equity-AI."""

import json
from pathlib import Path

import typer
from equity_core.config import load_config
from equity_infra.sqlite import SQLiteMigrator

from equity_api.main import create_app

app = typer.Typer(help="Equity-AI operational commands.")
database_app = typer.Typer(help="SQLite database operations.")
api_app = typer.Typer(help="API contract operations.")
app.add_typer(database_app, name="db")
app.add_typer(api_app, name="api")


@app.command("config")
def show_config() -> None:
    """Print sanitized effective configuration as JSON."""

    typer.echo(json.dumps(load_config().sanitized(), indent=2, sort_keys=True))


def _migrator() -> SQLiteMigrator:
    """Create a SQLite migrator from effective configuration."""

    config = load_config()
    return SQLiteMigrator(
        database_path=config.database_path,
        migrations_path=config.migrations_path,
    )


@database_app.command("migrate")
def migrate_database() -> None:
    """Apply all pending SQLite migrations."""

    applied_versions = _migrator().apply_all()
    if applied_versions:
        typer.echo(f"applied migrations: {', '.join(applied_versions)}")
    else:
        typer.echo("database already up to date")


@database_app.command("rollback")
def rollback_database() -> None:
    """Roll back the most recently applied SQLite migration."""

    rolled_back_version = _migrator().rollback_last()
    if rolled_back_version is None:
        typer.echo("no migrations to roll back")
    else:
        typer.echo(f"rolled back migration: {rolled_back_version}")


@database_app.command("status")
def database_status() -> None:
    """Print the current SQLite migration status."""

    migrator = _migrator()
    typer.echo(
        json.dumps(
            {
                "current_version": migrator.current_version(),
                "applied_versions": migrator.applied_versions(),
            },
            indent=2,
            sort_keys=True,
        )
    )


@api_app.command("openapi")
def export_openapi(output_path: Path = Path("docs/api/openapi.json")) -> None:
    """Generate and write the FastAPI OpenAPI contract."""

    config = load_config()
    app_instance = create_app(config)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(app_instance.openapi(), indent=2, sort_keys=True),
        encoding="utf-8",
    )
    typer.echo(f"wrote OpenAPI contract: {output_path}")


if __name__ == "__main__":
    app()
