# Equity-AI

Equity-AI is a local-first investment research operating system for turning SEC filings into persistent company knowledge.

The current implementation is Sprint 1: project foundations. It establishes the monorepo layout, typed configuration, service entrypoints, Docker Compose skeleton, documentation structure, ADR process, and test/static-analysis gates.

## Local Checks

```bash
uv sync --group dev
uv run ruff check .
uv run pytest
```

## Database Migrations

```bash
./scripts/equity-ai db migrate
./scripts/equity-ai db status
./scripts/equity-ai db rollback
```

## API Contract

```bash
./scripts/equity-ai api openapi --output-path docs/api/openapi.json
corepack pnpm --filter @equity-ai/api-client generate
```

## Local Services

```bash
docker compose up --build
```

The API exposes a foundational readiness endpoint at `http://localhost:8000/api/v1/system/health`.
