# Development Environment

Sprint 1 establishes the local developer foundation described in the EDD.

## Requirements

- Python 3.13
- uv
- Node.js 22 or newer
- pnpm 9
- Docker Compose

## Python Workflow

```bash
uv sync --group dev
uv run ruff check .
uv run pytest
```

## Database Workflow

```bash
./scripts/equity-ai db migrate
./scripts/equity-ai db status
./scripts/equity-ai db rollback
```

Migrations are reviewed SQL files under `migrations/sqlite`. Each migration must include both `up.sql` and `down.sql`.

## API Contract Workflow

```bash
./scripts/equity-ai api openapi --output-path docs/api/openapi.json
corepack pnpm --filter @equity-ai/api-client generate
```

Regenerate the OpenAPI artifact after any endpoint, DTO, or error-contract change.

## SEC Metadata Workflow

The API requires a descriptive SEC user agent:

```bash
EQUITY_AI_SEC_USER_AGENT="Equity-AI local research your-email@example.com"
```

Sprint 5 syncs metadata only. Raw filing documents are not downloaded until Sprint 6.

## Frontend Workflow

```bash
corepack enable
pnpm install
pnpm --filter @equity-ai/web dev
```

Frontend checks:

```bash
corepack pnpm --filter @equity-ai/api-client typecheck
corepack pnpm --filter @equity-ai/api-client test
corepack pnpm --filter @equity-ai/web test
corepack pnpm --filter @equity-ai/web lint
corepack pnpm --filter @equity-ai/web build
```

## Service Workflow

```bash
docker compose up --build
```

The API health endpoint is available at `/api/v1/system/health`.
