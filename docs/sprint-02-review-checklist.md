# Sprint 2 Review Checklist

## Architecture

- [ ] Domain package does not import SQLModel, SQLAlchemy, sqlite3, FastAPI, or file paths.
- [ ] SQLModel mappings live only in infrastructure.
- [ ] Repository implementation satisfies the domain protocol.
- [ ] Unit of work owns session commit, rollback, and close behavior.
- [ ] No API endpoints were added beyond Sprint 1 readiness.

## Migrations

- [ ] Every migration has `up.sql` and `down.sql`.
- [ ] Migration ledger records applied versions.
- [ ] Migration rollback is tested.
- [ ] SQLite PRAGMAs enable foreign keys, WAL, and busy timeout.
- [ ] Company identity tables match EDD chapter 20.1.

## Quality

- [ ] Unit tests pass.
- [ ] Integration tests pass against temporary SQLite files.
- [ ] Ruff check passes.
- [ ] Ruff format check passes.
- [ ] Frontend lint/build still pass.

