"""Worker process entrypoint for foundational service validation."""

import typer
from equity_core.config import load_config
from equity_core.logging import configure_logging
from loguru import logger

app = typer.Typer(help="Run Equity-AI background worker commands.")


@app.command()
def validate() -> None:
    """Validate worker configuration and emit a structured readiness log."""

    config = load_config()
    configure_logging(config, service_name="worker")
    logger.info("worker configuration validated", config=config.sanitized())
    typer.echo("worker ready")


if __name__ == "__main__":
    app()
