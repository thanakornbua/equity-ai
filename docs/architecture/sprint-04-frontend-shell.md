# Sprint 4 Frontend Shell

Sprint 4 implements the frontend shell roadmap item from the Engineering Design Document:

- route-aware Next.js application shell,
- persistent desktop sidebar and mobile navigation,
- base research workspace routes,
- TanStack Query provider,
- generated TypeScript API client package,
- admin runtime diagnostics page,
- frontend unit/component tests.

## Scope Boundary

This sprint intentionally does not implement SEC metadata lookup, company search, filing browsing, knowledge retrieval, financial charts, timeline extraction, report editing, or direct model runtime access. Those belong to later roadmap sprints.

## Frontend Shell Diagram

```mermaid
flowchart TB
    Layout[RootLayout]
    Providers[TanStack Query Provider]
    Shell[AppShell]
    Routes[Workspace Routes]
    Admin[Admin Console]
    Client[Generated API Client]
    API[FastAPI Admin/System Endpoints]

    Layout --> Providers
    Providers --> Shell
    Shell --> Routes
    Routes --> Admin
    Admin --> Client
    Client --> API
```

## Routes

| Route | Purpose |
| --- | --- |
| `/` | Research workspace entry |
| `/companies` | Company workspace shell |
| `/filings` | Filing browser shell |
| `/knowledge` | Knowledge explorer shell |
| `/financials` | Financial workbench shell |
| `/timeline` | Timeline shell |
| `/reports` | Report Studio shell |
| `/admin` | Runtime diagnostics console |

## API Client

The generated client lives in `packages/typescript/api-client/src/generated.ts` and is produced from `docs/api/openapi.json`.

```bash
corepack pnpm --filter @equity-ai/api-client generate
```

## Decisions

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Generated local client package | Keeps frontend aligned with OpenAPI | Generator must evolve with schema complexity |
| TanStack Query in root provider | Establishes server-state pattern early | Adds one frontend dependency |
| Admin page is the only live API page | Verifies API integration without pulling future product scope forward | Main research pages remain empty states until data APIs exist |
| No direct LLM access from frontend | Preserves EDD boundary | Model status remains backend-mediated |

