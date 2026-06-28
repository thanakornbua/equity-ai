# Sprint 5 SEC Metadata

Sprint 5 implements the SEC metadata roadmap item:

- company lookup by ticker, CIK, or name,
- SEC submissions metadata sync,
- local filing metadata persistence,
- company and filing API endpoints,
- generated TypeScript client update,
- frontend company lookup and filing metadata screens.

## Scope Boundary

This sprint intentionally does not download raw filing documents, parse filing HTML, parse XBRL, build source chunks, run LLM extraction, or create jobs. Raw artifact storage starts in Sprint 6.

## Metadata Flow

```mermaid
flowchart TB
    Web[React Company Lookup]
    API[FastAPI Companies Router]
    Service[CompanyMetadataService]
    SEC[SEC Metadata Client]
    UoW[SQLiteUnitOfWork]
    Companies[(companies / securities)]
    Filings[(filings)]

    Web --> API
    API --> Service
    Service --> SEC
    Service --> UoW
    UoW --> Companies
    UoW --> Filings
```

## API Endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /api/v1/companies?q=` | Search local companies and SEC ticker metadata |
| `POST /api/v1/companies/sync` | Sync company identity and recent SEC submissions metadata |
| `GET /api/v1/companies/{company_id}` | Get local company identity |
| `GET /api/v1/companies/{company_id}/filings` | List local SEC filing metadata |

## Decisions

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Synchronous metadata sync | Metadata-only sync is small and keeps Sprint 5 simple | Long-running raw downloads still need jobs later |
| SEC client behind protocol | Tests avoid live SEC dependency | More interface code |
| Store filing metadata before raw files | Enables browsing and planning downloads | Raw filing availability starts Sprint 6 |
| Frontend sync is explicit user action | Avoids surprise network calls | User must trigger sync |

