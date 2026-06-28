# Sprint 1 Review Checklist

## Architecture

- [ ] Monorepo layout matches EDD chapter 9 and chapter 38.
- [ ] Domain packages do not import infrastructure packages.
- [ ] Frontend does not call model runtimes.
- [ ] AI provider implementation is not introduced before Sprint 10.
- [ ] No SEC ingestion, database schema, or research workflow scope leaked into Sprint 1.

## Configuration

- [ ] Configuration is typed and validated.
- [ ] Production rejects disabled auth on non-loopback binding.
- [ ] Sanitized diagnostics do not expose SEC identity or secrets.

## Operations

- [ ] Docker Compose defines web, API, worker, and optional model service.
- [ ] Data paths are volume-backed and local-first.
- [ ] Development setup is documented.

## Quality

- [ ] Unit tests pass.
- [ ] Integration tests pass.
- [ ] Ruff check passes.
- [ ] Public APIs have docstrings or OpenAPI metadata.
- [ ] No placeholder code or TODO comments are present.

