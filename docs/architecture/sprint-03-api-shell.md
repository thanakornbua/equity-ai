# Sprint 3 API Shell

Sprint 3 implements the API shell roadmap item from the Engineering Design Document:

- FastAPI composition root,
- request trace middleware,
- structured API error envelope,
- sanitized admin config endpoint,
- SQLite database migration status endpoint,
- configured model runtime status endpoint,
- OpenAPI contract generation,
- committed OpenAPI artifact.

## Scope Boundary

This sprint intentionally does not implement company CRUD endpoints, SEC ingestion endpoints, job queue endpoints, authentication enforcement, report endpoints, or model provider adapters. Those belong to later roadmap sprints.

## API Shell Diagram

```mermaid
flowchart TB
    Client[API Client]
    Middleware[Trace Middleware]
    Router[FastAPI Routers]
    AdminService[AdminService]
    Config[AppConfig]
    Migrator[SQLiteMigrator]
    Errors[Exception Handlers]
    OpenAPI[docs/api/openapi.json]

    Client --> Middleware
    Middleware --> Router
    Router --> AdminService
    AdminService --> Config
    AdminService --> Migrator
    Router --> Errors
    Router --> OpenAPI
```

## Endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /api/v1/system/health` | API readiness, storage readiness, current DB migration |
| `GET /api/v1/admin/config` | sanitized runtime configuration |
| `GET /api/v1/admin/database` | SQLite migration status |
| `GET /api/v1/admin/models` | configured model provider status |

## Operational Commands

```bash
./scripts/equity-ai api openapi --output-path docs/api/openapi.json
```

## Decisions

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Envelope for JSON API responses | Gives frontend a stable contract | Slightly more verbose responses |
| Trace middleware | Correlates logs and API responses | Requires tests to set request state when calling routes directly |
| Admin model status is config-only | Provider adapters are Sprint 10 | Does not live-probe model runtime yet |
| OpenAPI committed to docs | Enables generated clients and review | Must be regenerated after endpoint changes |

