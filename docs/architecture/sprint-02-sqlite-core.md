# Sprint 2 SQLite Core

Sprint 2 implements the second roadmap item from the Engineering Design Document:

- reversible SQLite migration runner,
- migration ledger,
- company identity schema,
- domain company models,
- company repository protocol,
- SQLModel-backed repository implementation,
- SQLite unit of work,
- database CLI commands,
- unit and integration tests.

## Scope Boundary

This sprint intentionally does not expose company HTTP endpoints, SEC ingestion, filing tables, job queue tables, sqlite-vec indexes, or AI provider tables. Those belong to later sprints in the approved roadmap.

## Persistence Diagram

```mermaid
flowchart TB
    CLI[CLI db commands]
    Migrator[SQLiteMigrator]
    Migrations[Reviewed SQL migrations]
    DB[(SQLite database)]
    Domain[Domain repository protocol]
    UoW[SQLiteUnitOfWork]
    Repo[SQLiteCompanyRepository]
    Models[SQLModel table mappings]

    CLI --> Migrator
    Migrator --> Migrations
    Migrator --> DB
    UoW --> Repo
    Repo -.implements.-> Domain
    Repo --> Models
    Models --> DB
```

## Decisions

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Reversible paired SQL migrations | Makes rollback explicit and reviewable | More files per migration |
| Migration ledger in `schema_migrations` | Tracks applied versions locally | Adds one system table |
| Domain dataclasses and protocols | Keeps SQLModel out of business logic | Requires mapping code |
| SQLModel only in infrastructure | Aligns with Clean Architecture | More boilerplate |
| Unit of work owns session lifecycle | Provides clear transaction boundary | Callers must use context manager |

## Implemented Schema

| Table | Purpose |
| --- | --- |
| `companies` | issuer CIK and legal name |
| `company_aliases` | former names and searchable aliases |
| `securities` | ticker, exchange, security type, active state |
| `schema_migrations` | local migration ledger |

## Operational Commands

```bash
./scripts/equity-ai db migrate
./scripts/equity-ai db status
./scripts/equity-ai db rollback
```
