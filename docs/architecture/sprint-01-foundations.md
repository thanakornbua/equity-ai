# Sprint 1 Foundations

Sprint 1 implements the first roadmap item from the Engineering Design Document:

- monorepo structure,
- Python and TypeScript tooling definitions,
- typed shared configuration,
- structured logging setup,
- API and worker process entrypoints,
- Docker Compose skeleton,
- ADR process,
- foundational tests.

## Scope Boundary

This sprint intentionally does not implement SEC ingestion, SQLite migrations, provider adapters, persistent knowledge, or research workflows. Those belong to later sprints in the approved roadmap.

## Foundation Diagram

```mermaid
flowchart LR
    Web[Next.js web shell]
    API[FastAPI API]
    Worker[Typer worker command]
    Config[Typed AppConfig]
    Logs[Structured Loguru logging]
    Data[(Docker data volume)]

    Web --> API
    API --> Config
    Worker --> Config
    API --> Logs
    Worker --> Logs
    API --> Data
    Worker --> Data
```

## Review Notes

The API exposes only system readiness because Sprint 3 owns the broader API shell. The frontend displays deployable product identity and configured API base URL because Sprint 4 owns full frontend routing.

