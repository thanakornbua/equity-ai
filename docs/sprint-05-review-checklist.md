# Sprint 5 Review Checklist

## Architecture

- [ ] SEC HTTP access is contained in infrastructure.
- [ ] Business services depend on the SEC metadata protocol, not a concrete HTTP client.
- [ ] Filing metadata persistence is separate from raw filing storage.
- [ ] No raw filing download, parsing, XBRL, embeddings, LLM, or job queue scope was added.
- [ ] Frontend still communicates only with FastAPI through generated client methods.

## Persistence

- [ ] `0002_filing_metadata` has reversible `up.sql` and `down.sql`.
- [ ] `filings` has uniqueness on company plus accession number.
- [ ] Filing upsert is tested.
- [ ] Migration rollback is tested.

## API

- [ ] Company endpoints have operation IDs.
- [ ] Responses use API envelopes.
- [ ] Not-found cases use structured API errors.
- [ ] OpenAPI artifact is regenerated.
- [ ] TypeScript client is regenerated.

## Quality

- [ ] Python tests pass.
- [ ] Frontend tests pass.
- [ ] API client tests pass.
- [ ] Ruff check and format pass.
- [ ] Frontend lint/build pass.
- [ ] Docker Compose config validates.

