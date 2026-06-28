# Sprint 3 Review Checklist

## Architecture

- [ ] Routers contain no business logic.
- [ ] Admin diagnostics flow through an application service.
- [ ] Domain code remains free of FastAPI and infrastructure imports.
- [ ] No company, SEC, job, AI provider, report, or filing feature scope was added.
- [ ] Frontend does not call API routes beyond configured base URL display.

## API Contract

- [ ] Every endpoint has an operation ID.
- [ ] Successful JSON responses use the envelope model.
- [ ] Error responses use structured error envelopes.
- [ ] Trace IDs appear in response metadata and `X-Trace-Id`.
- [ ] `docs/api/openapi.json` is generated and committed.

## Operations

- [ ] `/api/v1/system/health` checks config, storage, and database migration status.
- [ ] `/api/v1/admin/config` excludes secrets and SEC identity.
- [ ] `/api/v1/admin/database` reports migration status.
- [ ] `/api/v1/admin/models` does not initialize model runtimes before Sprint 10.

## Quality

- [ ] Unit tests pass.
- [ ] Integration tests pass.
- [ ] Ruff check passes.
- [ ] Ruff format check passes.
- [ ] Frontend lint/build still pass.
- [ ] Docker Compose config validates.

