FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV UV_COMPILE_BYTECODE=1
ENV PYTHONPATH=/app/apps/api:/app/apps/worker:/app/apps/cli:/app/packages/python/equity_core:/app/packages/python/equity_domain:/app/packages/python/equity_infra:/app/packages/python/equity_ai:/app/packages/python/equity_sec:/app/packages/python/equity_financials:/app/packages/python/equity_reporting

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.5.29 /uv /uvx /bin/
COPY pyproject.toml README.md ./
RUN uv sync --no-dev

COPY apps ./apps
COPY packages ./packages

CMD ["uv", "run", "uvicorn", "equity_api.main:app", "--host", "0.0.0.0", "--port", "8000"]

