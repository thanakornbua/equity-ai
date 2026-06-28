# Sprint 4 Review Checklist

## Architecture

- [ ] Frontend uses the generated API client package.
- [ ] Frontend communicates only with FastAPI endpoints.
- [ ] No frontend code calls LLM runtimes directly.
- [ ] Research pages are route shells only; no SEC/data workflow scope was added.
- [ ] TanStack Query owns server-state fetching.

## API Client

- [ ] `docs/api/openapi.json` is the generator source.
- [ ] Generated client is committed.
- [ ] Generator fails on unsupported schema shapes.
- [ ] API client typecheck passes.
- [ ] API client tests pass.

## Frontend

- [ ] Routes exist for workspace, companies, filings, knowledge, financials, timeline, reports, and admin.
- [ ] Desktop and mobile navigation are usable.
- [ ] Admin page has loading and error states.
- [ ] Empty states do not invent product data.

## Quality

- [ ] Python tests still pass.
- [ ] API OpenAPI artifact consistency still passes.
- [ ] Frontend tests pass.
- [ ] Frontend lint passes.
- [ ] Frontend production build passes.
- [ ] Docker Compose config validates.

