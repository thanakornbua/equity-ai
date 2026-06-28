# Equity-AI Engineering Design Document

Status: Architecture Phase  
Audience: engineering, product, research operations, infrastructure  
Primary constraint: do not implement application code in this phase  
Target scale: local-first research operating system expected to exceed 100,000 lines of code

---

## 1 Executive Summary

Equity-AI is a local-first investment research operating system that transforms SEC filings and related company disclosures into persistent, structured company knowledge. The system is designed for professional research workflows where knowledge compounds over time. It is not a chatbot and not a one-off retrieval-augmented generation demo.

The core architectural principle is that filings are converted into durable facts, entities, timelines, financial statements, source-backed claims, and investment research artifacts. LLMs assist with extraction, synthesis, translation, validation, and drafting, but they are never the system of record. SQLite is the local knowledge system of record, augmented by `sqlite-vec` for semantic retrieval.

The platform runs locally on Apple Silicon laptops using MLX-LM, on Linux servers using llama.cpp or another interchangeable local runtime, and on Windows development machines through WSL2. Docker Compose provides repeatable deployment for the web interface, backend API, workers, storage services, and optional model runtime services.

Key decisions:

| Area | Decision | Rationale | Trade-off |
| --- | --- | --- | --- |
| Backend | FastAPI on Python 3.13 | Mature async API framework, strong typing, OpenAPI support | Requires disciplined layering to avoid framework leakage |
| Frontend | React with TypeScript | Rich terminal-like research UI, broad ecosystem | Requires careful state management and performance control |
| Database | SQLite | Local-first, portable, simple backup, embedded operation | Requires discipline around concurrent writes |
| Vector search | sqlite-vec | Keeps semantic index inside local database boundary | Less mature than dedicated vector databases |
| AI runtime | Provider abstraction | Swappable MLX-LM, llama.cpp, future OpenAI-compatible APIs | Adds interface design overhead |
| Workers | Separate worker process | Long-running filing pipelines should not block API | Requires job orchestration and observability |
| Source of truth | Structured facts with citations | Enables auditability and persistence | Slower initial ingestion than simple RAG |
| Bilingual output | English and Thai publishing layer | Supports target audience and report workflows | Requires translation QA and terminology management |

---

## 2 Product Vision

Equity-AI should feel closer to a research terminal than a conversational assistant. A user selects a company, sees accumulated knowledge, drills into filings, reviews timelines, inspects financial statements, asks source-backed research questions, and publishes bilingual reports. Historical filings are processed once into durable knowledge. Future filings update the company profile, timeline, financial database, risk register, management commentary, and thesis history.

The product philosophy:

| Principle | Meaning |
| --- | --- |
| Local-first | Research data, model execution, and knowledge should work without cloud dependency by default |
| Durable memory | Extracted knowledge persists across sessions and improves over time |
| Source-backed | Every material claim must trace to source documents, filing sections, table cells, or generated artifacts |
| Model-independent | Business workflows must survive model provider replacement |
| Research-native | The interface should support watchlists, company notebooks, timelines, filings, financial analysis, and report publication |
| Bilingual | English and Thai outputs are first-class artifacts, not afterthought translations |

Long-term product capabilities:

- SEC filing ingestion and update monitoring.
- Structured extraction from HTML, inline XBRL, classic XBRL, exhibits, and tables.
- Persistent company profiles.
- Financial statement normalization.
- Management commentary tracking.
- Risk factor and material event timeline.
- Research memo generation with citations.
- Bilingual report publishing.
- Local semantic search.
- Thesis tracking and evidence review.
- Plugin-based data sources and analysis modules.

---

## 3 Functional Requirements

### 3.1 Filing Acquisition

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-001 | Search companies by ticker, CIK, and name | Must |
| FR-002 | Download SEC company submissions metadata | Must |
| FR-003 | Download 10-K, 10-Q, 8-K, S-1, DEF 14A, and other configured filing types | Must |
| FR-004 | Store raw filing files immutably | Must |
| FR-005 | Track download status, retry attempts, checksums, and source URLs | Must |
| FR-006 | Support incremental filing updates | Must |
| FR-007 | Support manual filing import from local files | Should |

### 3.2 Parsing and Normalization

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-010 | Parse filing HTML into sections, headings, tables, and text blocks | Must |
| FR-011 | Parse XBRL facts and contexts | Must |
| FR-012 | Normalize financial statements across periods | Must |
| FR-013 | Preserve section order and source offsets where possible | Must |
| FR-014 | Detect duplicate filings and amended filings | Must |
| FR-015 | Extract exhibits and attachments metadata | Should |

### 3.3 Knowledge Extraction

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-020 | Extract source-backed company facts | Must |
| FR-021 | Extract business segments, products, geographies, customers, suppliers, competitors, and risks | Must |
| FR-022 | Extract timeline events from filings | Must |
| FR-023 | Extract management commentary and changes over time | Must |
| FR-024 | Create embeddings for semantic retrieval | Must |
| FR-025 | Detect conflicts between newly extracted facts and existing knowledge | Should |
| FR-026 | Support human review of high-impact facts | Should |

### 3.4 Research Workflows

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-030 | Company dashboard with profile, filings, financials, risks, and timeline | Must |
| FR-031 | Ask source-backed company questions against persistent knowledge | Must |
| FR-032 | Generate research briefs and long-form reports | Must |
| FR-033 | Publish English and Thai versions | Must |
| FR-034 | Compare facts across periods | Should |
| FR-035 | Track thesis notes and analyst annotations | Should |

### 3.5 Administration

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-040 | Configure model providers without changing business logic | Must |
| FR-041 | Configure storage paths, job limits, SEC identity, logging, and feature flags | Must |
| FR-042 | View job history and failures | Must |
| FR-043 | Export and back up local knowledge database | Must |
| FR-044 | Import a database backup | Should |

---

## 4 Non-functional Requirements

| Category | Requirement |
| --- | --- |
| Portability | macOS Apple Silicon, Ubuntu Linux, and Windows WSL2 are supported development/runtime targets |
| Local-first | Core functionality works without cloud APIs after filings and models are locally available |
| Maintainability | Clear module boundaries, stable interfaces, testable services, minimal framework coupling |
| Auditability | Every extracted fact and generated claim carries citation metadata |
| Reproducibility | Prompt versions, model versions, runtime parameters, and source checksums are recorded |
| Performance | Common company pages load under 1.5 seconds from local data |
| Reliability | Filing ingestion jobs are retryable and resumable |
| Observability | Structured logs, metrics, job traces, and audit events are available locally |
| Security | Local data is protected by file permissions, optional authentication, and careful secret handling |
| Extensibility | New filing types, data sources, model providers, and research agents can be added via interfaces |
| Internationalization | English and Thai publishing use stable terminology, locale-aware formatting, and review states |

---

## 5 User Personas

| Persona | Goals | Product Needs |
| --- | --- | --- |
| Fundamental analyst | Build and maintain deep company knowledge | Filings, timelines, financials, source citations, memo drafting |
| Portfolio manager | Review investment theses quickly | Dashboard, summaries, red flags, recent changes, report output |
| Research associate | Process filings and update models | Job workflows, extraction review, financial normalization |
| Thai-language publisher | Publish bilingual research | Translation memory, glossary, Thai formatting, side-by-side review |
| Technical operator | Run local deployment | Docker Compose, logs, backup, configuration, provider switching |
| Developer | Extend platform safely | Monorepo conventions, typed interfaces, tests, plugin contracts |

---

## 6 System Context Diagram

```mermaid
flowchart LR
    Analyst[Analyst / PM / Research Associate]
    Browser[React Web Interface]
    API[FastAPI Backend]
    Worker[Research Worker]
    DB[(SQLite + sqlite-vec)]
    Files[(Local File Storage)]
    Runtime[Local LLM Runtime]
    SEC[SEC EDGAR]
    Export[Published Reports]

    Analyst --> Browser
    Browser --> API
    API --> DB
    API --> Files
    API --> Worker
    Worker --> SEC
    Worker --> Files
    Worker --> DB
    Worker --> Runtime
    API --> Runtime
    API --> Export
```

Context decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Frontend never talks directly to LLM runtime | Keeps policy, logging, and citations centralized | Backend handles more orchestration |
| Workers own long-running ingestion | Prevents API request timeouts | Requires job status model |
| SQLite owns durable knowledge | Simplifies local operation and backup | Requires careful schema migrations |
| File storage keeps raw artifacts | Allows reprocessing and audit | Consumes disk space |

---

## 7 High-Level Architecture

```mermaid
flowchart TB
    subgraph UI[Frontend]
        ResearchUI[Research Workspace]
        FilingUI[Filing Browser]
        ReportUI[Report Publisher]
        AdminUI[Admin Console]
    end

    subgraph API[FastAPI Application]
        REST[REST API]
        Auth[Auth / Session Layer]
        Services[Application Services]
        DI[Dependency Container]
    end

    subgraph Domain[Domain Layer]
        Companies[Company Domain]
        Filings[Filing Domain]
        Knowledge[Knowledge Domain]
        Financials[Financial Domain]
        Reports[Report Domain]
    end

    subgraph Infra[Infrastructure]
        Repos[Repositories]
        Queue[Job Queue]
        FileStore[File Store]
        LLM[LLM Provider Gateway]
        Emb[Embedding Provider]
    end

    subgraph Data[Data Layer]
        SQLite[(SQLite)]
        Vec[(sqlite-vec)]
        Disk[(Local Files)]
    end

    UI --> REST
    REST --> Auth
    Auth --> Services
    Services --> Domain
    Services --> Infra
    Infra --> Data
    LLM --> Runtime[MLX-LM / llama.cpp / compatible runtime]
```

Layering rules:

| Layer | Owns | Must Not Own |
| --- | --- | --- |
| Frontend | Presentation, client state, user interactions | Business rules, direct database access, direct LLM calls |
| API | Request validation, authorization, application orchestration | Filing parsing internals, provider-specific inference details |
| Domain | Business concepts and invariants | FastAPI, SQL, React, file paths, HTTP clients |
| Infrastructure | SQLite, file I/O, external HTTP, model runtime adapters | Research workflow decisions |
| Worker | Asynchronous pipeline execution | UI state |

---

## 8 Detailed Component Architecture

```mermaid
flowchart LR
    subgraph Backend
        Routers[API Routers]
        AppSvc[Application Services]
        DomainSvc[Domain Services]
        Repositories[Repository Interfaces]
        UoW[Unit of Work]
    end

    subgraph Worker
        Scheduler[Job Scheduler]
        Executor[Job Executor]
        Pipelines[Pipelines]
        Agents[Extraction Agents]
    end

    subgraph AI
        PromptRegistry[Prompt Registry]
        LLMGateway[LLM Gateway]
        ProviderAdapters[Provider Adapters]
        EvalHarness[Evaluation Harness]
    end

    subgraph Storage
        SQLiteDB[(SQLite)]
        VecIndex[(sqlite-vec)]
        ArtifactStore[(Artifacts)]
    end

    Routers --> AppSvc
    AppSvc --> DomainSvc
    DomainSvc --> Repositories
    Repositories --> UoW
    UoW --> SQLiteDB
    Pipelines --> Agents
    Agents --> LLMGateway
    LLMGateway --> ProviderAdapters
    Agents --> Repositories
    Repositories --> VecIndex
    Pipelines --> ArtifactStore
    PromptRegistry --> Agents
    EvalHarness --> LLMGateway
```

Primary components:

| Component | Responsibility | Stable Interface |
| --- | --- | --- |
| Company Service | Company identity, profiles, watchlists | company repository and profile APIs |
| Filing Service | Filing metadata, sections, parsing status | filing repository and parser interfaces |
| Knowledge Service | Facts, claims, citations, conflicts, embeddings | knowledge repository and citation APIs |
| Financial Service | XBRL facts, statements, metrics, period alignment | financial repositories and normalizers |
| Report Service | Research drafts, translations, publications | report builder and publishing APIs |
| Job Service | Queue, status, retries, logs | job repository and worker contracts |
| LLM Gateway | Provider-neutral inference | chat, completion, embedding, rerank interfaces |
| Prompt Registry | Versioned prompts and templates | prompt lookup by task and version |

---

## 9 Monorepo Structure

Recommended root layout:

```text
equity-ai/
  apps/
    api/
    web/
    worker/
    cli/
  packages/
    python/
      equity_core/
      equity_domain/
      equity_infra/
      equity_ai/
      equity_sec/
      equity_financials/
      equity_reporting/
    typescript/
      api-client/
      ui/
      config/
  docs/
    architecture/
    adr/
    api/
    prompts/
    operations/
  migrations/
    sqlite/
  prompts/
    extraction/
    synthesis/
    translation/
    validation/
  tests/
    unit/
    integration/
    golden/
    fixtures/
  docker/
  scripts/
  data/
    raw/
    processed/
    exports/
```

Design decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Separate apps from reusable packages | Keeps deployables distinct from libraries | More initial setup |
| Domain packages do not import infrastructure packages | Preserves testability and provider independence | Requires dependency inversion discipline |
| Prompts are versioned files | Enables reproducibility and review | Prompt changes need migration-like control |
| Migrations live outside app packages | Makes database evolution visible | Requires migration tooling |
| Data directory is local and ignored by default | Prevents accidental commit of filings and research | Requires backup workflow |

---

## 10 Backend Architecture

Backend responsibilities:

- Serve REST APIs.
- Validate request and response models.
- Enforce authentication and authorization.
- Orchestrate application services.
- Submit jobs.
- Read local knowledge and artifacts.
- Stream job logs and report generation progress when needed.
- Expose OpenAPI specification.

Backend layering:

```mermaid
flowchart TB
    Router[FastAPI Router]
    DTO[Request / Response DTOs]
    AppService[Application Service]
    DomainService[Domain Service]
    RepoInterface[Repository Interface]
    InfraRepo[SQLite Repository]

    Router --> DTO
    Router --> AppService
    AppService --> DomainService
    DomainService --> RepoInterface
    RepoInterface --> InfraRepo
```

Rules:

| Rule | Rationale |
| --- | --- |
| Routers contain no business logic | Easier testing and API evolution |
| DTOs are separate from database models | Prevents schema leakage |
| Services receive dependencies through DI | Enables provider swaps and tests |
| Repositories return domain objects or read models | Avoids SQL coupling above infrastructure |
| Transactions are managed by unit-of-work boundaries | Keeps writes consistent |

Backend modules:

| Module | Examples |
| --- | --- |
| `companies` | search, profile, aliases, identifiers |
| `filings` | metadata, sections, raw artifact links |
| `financials` | facts, statements, metrics, charts |
| `knowledge` | facts, claims, citations, semantic search |
| `timeline` | events, deltas, period changes |
| `reports` | drafts, translations, exports |
| `jobs` | queue submission, status, logs |
| `admin` | health, config, backups, model status |

---

## 11 Frontend Architecture

Frontend responsibilities:

- Provide a research workspace, not a chat-first UI.
- Display accumulated company knowledge.
- Support filing drill-down and citation inspection.
- Manage long-running job state.
- Provide report editing and bilingual publishing workflows.
- Use generated API client types from OpenAPI.

Recommended stack:

| Concern | Choice |
| --- | --- |
| Framework | React with TypeScript |
| Data fetching | TanStack Query |
| Styling | Tailwind CSS plus shadcn/ui or equivalent component layer |
| Charts | ECharts for financial charts and timeline visualizations |
| Forms | React Hook Form plus schema validation |
| API client | Generated from OpenAPI |
| Tests | Vitest, React Testing Library, Playwright |

Primary screens:

| Screen | Purpose |
| --- | --- |
| Company Home | Overview, investment profile, latest changes, job status |
| Filing Browser | Filing list, sections, source viewer, extraction status |
| Knowledge Explorer | Facts, citations, semantic search, conflicts |
| Financial Workbench | Statements, metrics, period comparison, charting |
| Timeline | Material events, filing events, management commentary changes |
| Report Studio | English and Thai drafts, citations, export |
| Admin Console | runtime, jobs, backups, config validation |

Frontend state strategy:

| State Type | Location |
| --- | --- |
| Server cache | TanStack Query |
| URL state | route params and query params |
| Local editor state | component-local or lightweight store |
| Auth/session | dedicated session provider |
| Long-running jobs | server events or polling with backoff |

---

## 12 Worker Architecture

Workers execute durable jobs. A worker may run in the same Docker Compose project as the API or as a standalone process on a local machine.

```mermaid
flowchart TB
    Queue[(jobs table)]
    Lease[Lease Job]
    Execute[Execute Pipeline]
    Checkpoint[Write Checkpoint]
    Artifacts[Store Artifacts]
    Knowledge[Persist Knowledge]
    Complete[Mark Complete]
    Fail[Mark Failed / Retry]

    Queue --> Lease
    Lease --> Execute
    Execute --> Checkpoint
    Execute --> Artifacts
    Execute --> Knowledge
    Execute --> Complete
    Execute --> Fail
    Fail --> Queue
```

Worker job types:

| Job Type | Description |
| --- | --- |
| `sec.sync_company` | Fetch SEC submissions and filing metadata |
| `filing.download` | Download filing package and artifacts |
| `filing.parse` | Parse HTML, sections, tables, XBRL |
| `knowledge.extract` | Extract facts, risks, segments, events |
| `financial.normalize` | Normalize XBRL into statements and metrics |
| `embedding.build` | Build chunk and fact embeddings |
| `profile.refresh` | Recompute company profile from durable knowledge |
| `report.generate` | Generate report draft with citations |
| `report.translate` | Produce Thai or English version from approved source |
| `maintenance.backup` | Create local database and artifact backup |

Worker decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Store jobs in SQLite initially | Avoids extra infrastructure for local-first deployment | Lower throughput than Redis-backed queues |
| Use leases and heartbeats | Allows crash recovery | More job state fields |
| Pipelines write checkpoints | Long filing jobs can resume | Pipeline code must be idempotent |
| Workers are horizontally repeatable with write locks | Enables server deployment | SQLite write contention must be managed |

---

## 13 AI Runtime Abstraction

The AI runtime abstraction isolates model inference from business logic.

```mermaid
flowchart LR
    DomainTask[Domain Task]
    PromptBuilder[Prompt Builder]
    LLMInterface[LLM Interface]
    Provider[Provider Adapter]
    Runtime[MLX-LM / llama.cpp / OpenAI-compatible]
    Recorder[Run Recorder]

    DomainTask --> PromptBuilder
    PromptBuilder --> LLMInterface
    LLMInterface --> Provider
    Provider --> Runtime
    LLMInterface --> Recorder
```

Capabilities:

| Capability | Required | Notes |
| --- | --- | --- |
| Chat completion | Yes | Structured and free-form outputs |
| Text completion | Optional | Useful for llama.cpp-style runtimes |
| Structured output | Yes | JSON schema or constrained parsing |
| Embeddings | Yes | Dedicated model preferred |
| Streaming | Should | Report drafting and UI progress |
| Token counting | Should | Cost and context planning even for local models |
| Model metadata | Yes | Runtime, model id, context window, quantization |

Runtime selection:

| Platform | Preferred Runtime | Notes |
| --- | --- | --- |
| macOS Apple Silicon | MLX-LM | Best local acceleration path |
| Ubuntu Linux | llama.cpp server | Broad model support and quantization |
| Windows | WSL2 with llama.cpp or API-compatible local runtime | Keep native Windows out of critical path |
| Future cloud | OpenAI-compatible adapter | Optional, not required for local-first core |

---

## 14 LLM Provider Interface

Provider-neutral contracts:

| Interface | Responsibility |
| --- | --- |
| `ChatModelProvider` | Generate conversational or instruction-following outputs |
| `StructuredModelProvider` | Generate schema-constrained data |
| `EmbeddingProvider` | Produce vector embeddings |
| `RerankProvider` | Optional reranking for retrieved evidence |
| `ModelRegistry` | Expose configured models and capabilities |
| `InferenceRecorder` | Persist prompt, model, parameters, output hash, and errors |

Request fields:

| Field | Description |
| --- | --- |
| task name | stable identifier such as `risk_factor_extract` |
| prompt version | immutable prompt template version |
| input references | source chunk IDs, filing IDs, fact IDs |
| model preferences | quality, speed, context length, language |
| decoding parameters | temperature, top-p, max tokens |
| output schema | expected structured output contract |
| cancellation token | worker and API cancellation support |

Response fields:

| Field | Description |
| --- | --- |
| text or structured payload | generated content |
| validation status | schema and semantic validation result |
| token usage | prompt and completion token estimate |
| model metadata | provider, model id, quantization, runtime |
| timings | queue, prompt, generation, validation |
| trace id | link to logs and audit records |

Design rules:

- Business services depend only on provider interfaces.
- Provider adapters are infrastructure.
- Prompt templates are versioned artifacts.
- Prompt outputs are validated before persistence.
- Model-specific workarounds are contained in adapters or task policies.
- No domain table stores provider-specific opaque state as required data.

---

## 15 Agent Specifications

Agents are deterministic workflow components that may call tools, parsers, databases, and LLM providers. They are not autonomous chat personas. Each agent has a bounded task, input contract, output contract, validation rules, and retry policy.

| Agent | Purpose | Inputs | Outputs |
| --- | --- | --- | --- |
| Filing Classifier | Identify filing type, amendment status, relevant exhibits | filing metadata, raw files | filing classification record |
| Section Parser | Split filing into canonical sections | filing HTML | filing sections and chunks |
| XBRL Extractor | Extract facts, units, periods, dimensions | XBRL package | normalized financial facts |
| Business Extractor | Extract products, segments, geography, business model | sections | source-backed business facts |
| Risk Extractor | Extract and classify risks | risk sections | risk facts and changes |
| Event Extractor | Build material event timeline | filings and sections | timeline events |
| Management Commentary Agent | Track MD&A commentary and guidance changes | MD&A sections | commentary facts and deltas |
| Conflict Detector | Compare new facts with existing knowledge | facts, company profile | conflict records |
| Profile Builder | Generate current company profile | approved facts, financials, timeline | profile snapshot |
| Research Synthesizer | Generate memos and report sections | curated evidence | cited draft sections |
| Claim Validator | Validate generated claims against sources | draft claims, citations | validation results |
| Translation Agent | Translate approved report sections | source report, glossary | Thai or English translation |

Agent lifecycle:

```mermaid
sequenceDiagram
    participant Worker
    participant Agent
    participant Repo
    participant LLM
    participant Validator

    Worker->>Repo: load source inputs
    Worker->>Agent: execute task
    Agent->>LLM: request structured output
    LLM-->>Agent: candidate output
    Agent->>Validator: validate schema and citations
    Validator-->>Agent: validation result
    Agent->>Repo: persist accepted outputs
    Agent-->>Worker: task result and metrics
```

Agent standards:

- Every agent must be idempotent for the same source version.
- Every persisted output must reference input source IDs.
- Every LLM output must pass schema validation.
- High-impact extraction tasks must support human review states.
- Agents must not call concrete provider adapters directly.

---

## 16 Knowledge Base Design

The knowledge base stores durable, source-backed knowledge. It is not a bag of embeddings.

Core concepts:

| Concept | Description |
| --- | --- |
| Source document | Raw filing, exhibit, transcript, or imported document |
| Section | Logical part of a source document |
| Chunk | Retrieval-sized text segment with location metadata |
| Fact | Atomic source-backed statement about a company |
| Claim | Report or profile statement derived from one or more facts |
| Citation | Link from fact or claim to source document, section, chunk, table, or XBRL cell |
| Entity | Company, person, product, segment, customer, supplier, geography |
| Relationship | Typed connection between entities |
| Event | Time-bounded material occurrence |
| Profile snapshot | Company profile state at a point in time |

Knowledge object states:

| State | Meaning |
| --- | --- |
| extracted | Generated by parser or agent |
| validated | Passed automated validation |
| reviewed | Approved by human or trusted policy |
| superseded | Replaced by newer knowledge |
| conflicted | Contradicts existing knowledge |
| rejected | Not accepted for company knowledge |

Semantic retrieval:

- Use `sqlite-vec` for chunk embeddings, fact embeddings, and report section embeddings.
- Retrieval must return source IDs and citation metadata.
- Retrieval results should be filtered by company, document type, date range, fact type, and review state before vector search where possible.
- Semantic retrieval is evidence discovery, not authority. The database remains the source of truth.

---

## 17 Company Profile Design

The company profile is a generated, durable snapshot built from validated facts, financial data, and timeline events.

Profile sections:

| Section | Contents |
| --- | --- |
| Identity | CIK, tickers, exchange, legal name, aliases |
| Business Summary | products, services, revenue model, customers |
| Segments | operating segments, segment economics, changes |
| Geography | revenue and operations by region |
| Management | executives, board, key changes |
| Financial Snapshot | revenue, margins, cash flow, leverage, shares |
| Capital Allocation | buybacks, dividends, M&A, capex |
| Risk Register | key risks, changes, source filings |
| Competitive Position | competitors, moat indicators, market structure |
| Timeline Summary | recent and material historical events |
| Research Notes | analyst-maintained thesis notes |

Profile generation policy:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Store profile snapshots rather than only rendering live | Enables time travel and reproducibility | Consumes more storage |
| Profile claims cite underlying facts | Supports audit and trust | More complex data model |
| Profile refresh is a job | Expensive synthesis should not block UI | Profile may lag until job completes |
| Human annotations are separate from generated facts | Preserves analyst ownership | UI must merge views |

---

## 18 Timeline Design

The timeline is a chronological research object combining filings, extracted events, financial periods, management changes, corporate actions, and analyst notes.

Event types:

| Type | Examples |
| --- | --- |
| filing | 10-K filed, 10-Q filed, 8-K filed |
| financial_period | fiscal quarter/year ended |
| corporate_action | acquisition, divestiture, dividend, buyback |
| management | CEO change, CFO change |
| risk_change | new material risk, removed risk, escalated risk |
| segment_change | new segment, discontinued operation |
| guidance | outlook, targets, withdrawn guidance |
| legal | litigation, regulatory action |
| analyst_note | user-created research note |

Timeline diagram:

```mermaid
flowchart LR
    Filing[Filing] --> Section[Source Section]
    Section --> Extractor[Event Extractor]
    Extractor --> Event[Timeline Event]
    Event --> Citation[Citation]
    Event --> Profile[Profile Snapshot]
    Analyst[Analyst Note] --> Event
```

Ordering rules:

- Events have an event date, source date, and ingestion date.
- If the event date is uncertain, store precision as day, month, quarter, year, or unknown.
- Timeline filters must support event type, source, confidence, and review state.
- Events may link to financial periods but should not duplicate financial facts.

---

## 19 Financial Database

The financial database stores normalized XBRL facts, statement line items, derived metrics, and period mappings.

Financial principles:

| Principle | Meaning |
| --- | --- |
| Preserve raw facts | Never discard original XBRL concept, unit, decimals, dimensions, or context |
| Normalize separately | Canonical line items are derived from raw facts |
| Version calculations | Derived metrics need formula versions |
| Period-aware | Duration and instant facts must be handled differently |
| Restatement-aware | Amended filings and restated values must be traceable |

Financial layers:

```mermaid
flowchart TB
    RawXBRL[Raw XBRL Facts]
    Contexts[Contexts / Units / Dimensions]
    Mapping[Concept Mapping]
    Statements[Canonical Statements]
    Metrics[Derived Metrics]
    Charts[Frontend Charts]

    RawXBRL --> Contexts
    RawXBRL --> Mapping
    Mapping --> Statements
    Statements --> Metrics
    Metrics --> Charts
```

Canonical statements:

| Statement | Examples |
| --- | --- |
| Income Statement | revenue, gross profit, operating income, net income, EPS |
| Balance Sheet | cash, receivables, inventory, debt, equity |
| Cash Flow | CFO, capex, FCF, buybacks, dividends |
| Segment Statement | segment revenue, operating income, assets |
| Share Data | diluted shares, basic shares, treasury stock |

---

## 20 SQLite Schema

This chapter defines logical tables and fields. Exact migration files should be created during implementation.

### 20.1 Identity and Source Tables

| Table | Key Fields | Notes |
| --- | --- | --- |
| `companies` | `id`, `cik`, `legal_name`, `created_at`, `updated_at` | one row per issuer |
| `company_aliases` | `id`, `company_id`, `alias`, `alias_type` | names, former names |
| `securities` | `id`, `company_id`, `ticker`, `exchange`, `security_type`, `active` | ticker history |
| `filings` | `id`, `company_id`, `accession_number`, `form_type`, `filed_at`, `period_end`, `is_amendment`, `status` | filing metadata |
| `source_documents` | `id`, `filing_id`, `document_type`, `path`, `sha256`, `mime_type`, `source_url` | raw files |
| `filing_sections` | `id`, `filing_id`, `parent_id`, `canonical_name`, `heading`, `sequence`, `source_location` | document structure |
| `source_chunks` | `id`, `section_id`, `chunk_index`, `text`, `token_count`, `source_location` | retrieval unit |

### 20.2 Knowledge Tables

| Table | Key Fields | Notes |
| --- | --- | --- |
| `entities` | `id`, `company_id`, `entity_type`, `name`, `normalized_name` | products, people, segments |
| `entity_relationships` | `id`, `subject_entity_id`, `object_entity_id`, `relationship_type`, `valid_from`, `valid_to` | graph edges |
| `facts` | `id`, `company_id`, `fact_type`, `statement`, `value_json`, `confidence`, `state`, `valid_from`, `valid_to` | atomic facts |
| `fact_citations` | `id`, `fact_id`, `source_document_id`, `section_id`, `chunk_id`, `quote_hash`, `location_json` | source backing |
| `claims` | `id`, `company_id`, `claim_type`, `statement`, `state`, `generated_by_run_id` | report/profile claims |
| `claim_citations` | `id`, `claim_id`, `fact_id`, `citation_role` | claim evidence |
| `knowledge_conflicts` | `id`, `company_id`, `new_fact_id`, `existing_fact_id`, `conflict_type`, `status` | conflict review |

### 20.3 Timeline and Profile Tables

| Table | Key Fields | Notes |
| --- | --- | --- |
| `timeline_events` | `id`, `company_id`, `event_type`, `title`, `description`, `event_date`, `date_precision`, `state` | durable events |
| `timeline_event_citations` | `id`, `event_id`, `source_document_id`, `section_id`, `chunk_id` | event evidence |
| `company_profile_snapshots` | `id`, `company_id`, `as_of_date`, `profile_json`, `state`, `generated_by_run_id` | profile versions |
| `profile_claims` | `id`, `profile_snapshot_id`, `claim_id`, `section_name`, `sequence` | profile composition |

### 20.4 Financial Tables

| Table | Key Fields | Notes |
| --- | --- | --- |
| `xbrl_contexts` | `id`, `filing_id`, `context_ref`, `period_start`, `period_end`, `instant`, `dimensions_json` | XBRL context |
| `xbrl_units` | `id`, `filing_id`, `unit_ref`, `unit_json` | XBRL units |
| `xbrl_facts` | `id`, `filing_id`, `concept`, `label`, `value`, `unit_id`, `context_id`, `decimals`, `source_location` | raw facts |
| `financial_periods` | `id`, `company_id`, `fiscal_year`, `fiscal_period`, `period_start`, `period_end` | canonical periods |
| `financial_line_items` | `id`, `company_id`, `period_id`, `statement_type`, `line_item`, `value`, `unit`, `source_xbrl_fact_id` | normalized facts |
| `financial_metrics` | `id`, `company_id`, `period_id`, `metric_name`, `value`, `formula_version` | derived metrics |

### 20.5 AI, Jobs, and Reports

| Table | Key Fields | Notes |
| --- | --- | --- |
| `jobs` | `id`, `job_type`, `status`, `priority`, `payload_json`, `attempts`, `leased_until`, `created_at` | queue |
| `job_events` | `id`, `job_id`, `event_type`, `message`, `metadata_json`, `created_at` | job log |
| `ai_runs` | `id`, `task_name`, `prompt_version`, `provider`, `model`, `input_hash`, `output_hash`, `status`, `created_at` | audit |
| `embeddings` | `id`, `owner_type`, `owner_id`, `model`, `dimension`, `vector_ref`, `created_at` | vector metadata |
| `reports` | `id`, `company_id`, `report_type`, `language`, `title`, `state`, `created_at` | report root |
| `report_sections` | `id`, `report_id`, `section_key`, `title`, `body`, `sequence`, `validation_state` | report content |
| `report_exports` | `id`, `report_id`, `format`, `path`, `sha256`, `created_at` | exported artifacts |

SQLite decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Use integer primary keys internally | Fast joins and compact indexes | External IDs require separate fields |
| Store JSON for flexible metadata only | Allows parser/runtime-specific details | Must avoid hiding core query fields in JSON |
| Use WAL mode | Better concurrent read behavior | Requires backup process to handle WAL |
| Use foreign keys | Protects integrity | Requires migration discipline |
| Use created/updated timestamps consistently | Audit and sync support | Slight write overhead |

---

## 21 Entity Relationship Diagram

```mermaid
erDiagram
    COMPANIES ||--o{ SECURITIES : has
    COMPANIES ||--o{ COMPANY_ALIASES : has
    COMPANIES ||--o{ FILINGS : files
    FILINGS ||--o{ SOURCE_DOCUMENTS : contains
    FILINGS ||--o{ FILING_SECTIONS : parsed_into
    FILING_SECTIONS ||--o{ SOURCE_CHUNKS : split_into
    COMPANIES ||--o{ ENTITIES : mentions
    ENTITIES ||--o{ ENTITY_RELATIONSHIPS : subject
    COMPANIES ||--o{ FACTS : has
    FACTS ||--o{ FACT_CITATIONS : supported_by
    SOURCE_CHUNKS ||--o{ FACT_CITATIONS : cites
    COMPANIES ||--o{ CLAIMS : has
    CLAIMS ||--o{ CLAIM_CITATIONS : supported_by
    FACTS ||--o{ CLAIM_CITATIONS : evidence_for
    COMPANIES ||--o{ TIMELINE_EVENTS : has
    TIMELINE_EVENTS ||--o{ TIMELINE_EVENT_CITATIONS : supported_by
    COMPANIES ||--o{ COMPANY_PROFILE_SNAPSHOTS : has
    COMPANY_PROFILE_SNAPSHOTS ||--o{ PROFILE_CLAIMS : contains
    CLAIMS ||--o{ PROFILE_CLAIMS : included_in
    FILINGS ||--o{ XBRL_FACTS : has
    XBRL_CONTEXTS ||--o{ XBRL_FACTS : contextualizes
    XBRL_UNITS ||--o{ XBRL_FACTS : units
    COMPANIES ||--o{ FINANCIAL_PERIODS : has
    FINANCIAL_PERIODS ||--o{ FINANCIAL_LINE_ITEMS : contains
    FINANCIAL_PERIODS ||--o{ FINANCIAL_METRICS : contains
    COMPANIES ||--o{ REPORTS : publishes
    REPORTS ||--o{ REPORT_SECTIONS : contains
    REPORTS ||--o{ REPORT_EXPORTS : exports
    JOBS ||--o{ JOB_EVENTS : logs
```

---

## 22 API Specification

API principles:

- REST first.
- OpenAPI is the contract.
- JSON responses use explicit versioned DTOs.
- Long-running work returns job IDs.
- Large artifacts are downloaded through artifact endpoints.
- Errors use a consistent envelope.

Endpoint groups:

| Group | Example Endpoints |
| --- | --- |
| Companies | `GET /companies`, `POST /companies/sync`, `GET /companies/{id}` |
| Filings | `GET /companies/{id}/filings`, `GET /filings/{id}`, `GET /filings/{id}/sections` |
| Knowledge | `GET /companies/{id}/facts`, `POST /companies/{id}/knowledge/search`, `GET /facts/{id}/citations` |
| Financials | `GET /companies/{id}/financials/statements`, `GET /companies/{id}/financials/metrics` |
| Timeline | `GET /companies/{id}/timeline`, `POST /companies/{id}/timeline/notes` |
| Profiles | `GET /companies/{id}/profile`, `POST /companies/{id}/profile/refresh` |
| Reports | `GET /companies/{id}/reports`, `POST /companies/{id}/reports`, `POST /reports/{id}/translate`, `POST /reports/{id}/export` |
| Jobs | `GET /jobs`, `GET /jobs/{id}`, `POST /jobs/{id}/cancel` |
| Admin | `GET /health`, `GET /admin/config`, `GET /admin/models`, `POST /admin/backup` |

Response envelope:

| Field | Description |
| --- | --- |
| `data` | response payload |
| `meta` | pagination, trace id, warnings |
| `errors` | empty for success, populated for partial or failed requests |

Pagination:

- Cursor pagination for lists that can grow indefinitely.
- Offset pagination is acceptable only for small admin lists.
- Search APIs should return result score, source type, and citation summary.

---

## 23 OpenAPI Design

OpenAPI is generated from FastAPI and committed as a reviewed artifact for frontend client generation.

Rules:

| Rule | Rationale |
| --- | --- |
| Every endpoint has operation ID | Stable generated clients |
| DTO names are versioned when contracts break | Smooth migrations |
| Error responses are documented | Predictable UI handling |
| Job-returning endpoints document job type and payload summary | Easier client progress tracking |
| Tags match endpoint groups | Clean generated docs |
| Internal admin endpoints are clearly tagged | Avoid accidental public contract confusion |

Versioning strategy:

- Start with `/api/v1`.
- Additive changes are allowed within v1.
- Breaking DTO or semantic changes require v2 endpoints or versioned DTOs.
- Internal worker interfaces are not public OpenAPI contracts.

---

## 24 Authentication Strategy

Initial local-first deployments may run in single-user mode, but authentication must be designed early.

Modes:

| Mode | Description | Use Case |
| --- | --- | --- |
| disabled | no auth, loopback-only | private local development |
| local password | single local admin account | laptop use |
| token | static bearer or generated API tokens | local scripts and CLI |
| reverse proxy | trust authenticated proxy headers | server deployment |

Authorization:

| Role | Permissions |
| --- | --- |
| viewer | read companies, filings, knowledge, reports |
| analyst | create notes, run research jobs, generate reports |
| admin | manage config, backups, providers, destructive operations |

Security decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Auth can be disabled only for loopback/local mode | Development convenience | Must guard production config |
| No secrets in database when avoidable | Easier backups and sharing | Requires environment configuration |
| API tokens are hashed at rest | Reduces credential exposure | Token display only at creation |

---

## 25 Job Queue Architecture

SQLite-backed queue model:

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> leased
    leased --> running
    running --> succeeded
    running --> failed
    running --> retrying
    retrying --> queued
    leased --> queued: lease expired
    queued --> cancelled
    running --> cancelling
    cancelling --> cancelled
```

Job fields:

| Field | Purpose |
| --- | --- |
| type | worker dispatch key |
| payload | validated job input |
| priority | scheduling order |
| status | lifecycle state |
| attempts | retry count |
| max_attempts | retry limit |
| lease_owner | worker identity |
| leased_until | crash recovery |
| idempotency_key | prevents duplicates |
| progress_current/progress_total | UI progress |

Queue decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Use SQLite queue for v1 | Simple local-first operation | Not ideal for high concurrency |
| Add adapter boundary for future queues | Allows Redis/Postgres later | More abstraction up front |
| Use idempotency keys | Prevent duplicate ingestion | Requires careful key design |
| Store job events separately | UI can show detailed progress | More writes |

---

## 26 File Storage

File storage contains raw filings, parsed artifacts, exports, backups, and temporary job outputs.

Directory model:

```text
data/
  raw/sec/{cik}/{accession}/
  processed/{company_id}/{filing_id}/
  embeddings/
  reports/{company_id}/{report_id}/
  backups/
  tmp/
```

Storage policies:

| Policy | Description |
| --- | --- |
| immutable raw files | Raw SEC artifacts are never modified |
| content hashes | Every stored artifact has SHA-256 where practical |
| database references paths | SQLite stores relative paths from data root |
| exports are artifacts | PDF, Markdown, HTML, and DOCX outputs are stored and checksummed |
| temp cleanup | Temporary job files are cleaned by maintenance jobs |

Trade-offs:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Files on disk rather than BLOBs | Easier inspection and backup of large artifacts | Need path consistency |
| Relative paths | Portable data directory | Requires configured data root |
| No deduplication initially beyond hashes | Simpler implementation | Some duplicate disk usage |

---

## 27 Docker Architecture

Compose services:

| Service | Purpose |
| --- | --- |
| `web` | React frontend |
| `api` | FastAPI backend |
| `worker` | background jobs |
| `model` | optional llama.cpp-compatible runtime |
| `docs` | optional API/docs preview |

```mermaid
flowchart LR
    Browser --> Web[web container]
    Web --> API[api container]
    API --> Volume[(data volume)]
    Worker[worker container] --> Volume
    API --> Model[model runtime container]
    Worker --> Model
    API --> DB[(SQLite file in volume)]
    Worker --> DB
```

Docker decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| SQLite file lives on mounted volume | Persistent local data | File permissions must be correct |
| API and worker share same image when practical | Reduces build complexity | Entrypoint controls role |
| MLX-LM runs outside Docker on macOS | Docker cannot efficiently access Apple Neural Engine/Metal stack | Slightly different macOS runtime topology |
| llama.cpp may run in container on Linux | Repeatable server deployment | GPU pass-through setup varies |

---

## 28 Development Environment

Supported development targets:

| Environment | Notes |
| --- | --- |
| macOS Apple Silicon | Preferred for MLX-LM local inference |
| Windows WSL2 Ubuntu | Preferred Windows path; run Docker Desktop with WSL integration |
| Ubuntu Linux | Preferred production-like environment |

Tooling:

| Tool | Purpose |
| --- | --- |
| Python 3.13 | backend, worker, CLI |
| uv | Python dependency and environment management |
| Ruff | linting and formatting |
| Pytest | Python tests |
| Node LTS | frontend |
| pnpm | frontend package management |
| Docker Compose | local stack |
| SQLite CLI | inspection and debugging |

Development rules:

- Use `.env` files for local configuration.
- Never commit local data, SEC downloads, model files, or secrets.
- Provide seed fixtures for tests rather than relying on live SEC calls.
- Use fake LLM providers in tests.
- Generate frontend API clients from committed OpenAPI specs.

---

## 29 Production Deployment

Production deployment for v1 means a controlled local or server deployment, not a multi-tenant SaaS.

Topology:

```mermaid
flowchart TB
    User[Authorized User]
    Proxy[Reverse Proxy / TLS]
    Web[Web]
    API[API]
    Worker[Worker]
    Model[Local Model Runtime]
    Data[(Encrypted or protected data volume)]
    Backup[(Backup Target)]

    User --> Proxy
    Proxy --> Web
    Proxy --> API
    API --> Data
    Worker --> Data
    API --> Model
    Worker --> Model
    Data --> Backup
```

Deployment decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Docker Compose first | Simple operations and local parity | Less orchestration than Kubernetes |
| Reverse proxy handles TLS | Keeps app simpler | Requires external proxy config |
| One database per deployment | Local-first and single-tenant | Collaboration requires later sync design |
| Backup is explicit operational feature | Research data is valuable | Backup scheduling must be configured |

---

## 30 Logging

Logging requirements:

| Requirement | Description |
| --- | --- |
| structured logs | JSON logs for API and workers |
| trace IDs | request, job, and AI run correlation |
| job logs | user-visible job events plus detailed system logs |
| redaction | secrets, tokens, and sensitive local paths redacted where appropriate |
| log levels | debug, info, warning, error, critical |

Log fields:

| Field | Description |
| --- | --- |
| timestamp | UTC timestamp |
| level | log severity |
| service | api, worker, web, model-proxy |
| trace_id | request or workflow trace |
| job_id | background job id |
| company_id | when applicable |
| filing_id | when applicable |
| ai_run_id | when applicable |
| message | human-readable event |
| metadata | structured context |

Decision: keep operational logs separate from durable research audit records. Logs are for debugging; audit records are part of reproducibility.

---

## 31 Monitoring

Local-first monitoring should be useful without requiring cloud observability.

Metrics:

| Metric | Purpose |
| --- | --- |
| API request latency | detect slow endpoints |
| API error count | detect regressions |
| job queue depth | monitor backlog |
| job duration by type | identify pipeline bottlenecks |
| model tokens per second | runtime performance |
| model error rate | provider health |
| SQLite write duration | database contention |
| disk usage | storage capacity |
| extraction validation failures | prompt and parser quality |

Health checks:

| Check | Meaning |
| --- | --- |
| API liveness | process is running |
| API readiness | database and config usable |
| worker readiness | can lease jobs |
| model readiness | configured provider available |
| storage readiness | data root writable |

Monitoring decision: expose Prometheus-style metrics where practical, but keep a built-in admin dashboard for local users who do not run Prometheus.

---

## 32 Configuration Management

Configuration sources, highest priority first:

1. CLI flags for one-off commands.
2. Environment variables.
3. `.env` files.
4. local config file.
5. defaults.

Configuration categories:

| Category | Examples |
| --- | --- |
| app | environment, log level, auth mode |
| storage | data root, backup path, temp path |
| database | SQLite path, WAL settings, busy timeout |
| SEC | user agent identity, rate limits, filing types |
| AI | provider, model, context window, temperature defaults |
| embeddings | embedding model, dimension, batch size |
| jobs | worker count, lease timeout, retry limits |
| frontend | API base URL, feature flags |

Rules:

- Validate config at startup.
- Fail fast on unsafe production config.
- Do not read environment variables directly in domain code.
- Expose sanitized config through admin API.
- Record effective AI task configuration in `ai_runs`.

---

## 33 Testing Strategy

Test layers:

| Layer | Purpose |
| --- | --- |
| unit | domain logic, parsers, mappers, services |
| integration | SQLite repositories, API endpoints, worker pipelines |
| golden | filing parsing and extraction snapshots |
| contract | OpenAPI and provider interfaces |
| frontend component | UI behavior |
| end-to-end | complete company ingestion and report flow |
| evaluation | LLM extraction quality and translation quality |

Testing decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Fake LLM provider for deterministic tests | Stable CI | Does not prove model quality |
| Golden SEC fixtures | Protect parser behavior | Fixtures need maintenance |
| Live SEC tests are opt-in | Avoid flaky CI and rate-limit issues | Less continuous live coverage |
| Database tests use temporary SQLite files | Close to production | Slightly slower than pure mocks |
| Prompt evaluations are separate from unit tests | Model behavior is probabilistic | Requires evaluation harness |

Coverage targets:

- Domain and service unit coverage: 90% or higher.
- Repository integration coverage: high-value paths and migrations.
- Frontend critical workflow coverage: company page, filing browser, report studio.
- Prompt extraction evaluation: precision/recall targets per agent before production use.

---

## 34 Performance Targets

| Operation | Target |
| --- | --- |
| Company dashboard load from warm local DB | p95 under 1.5 seconds |
| Filing list load for one company | p95 under 800 ms |
| Filing section viewer load | p95 under 1 second for indexed sections |
| Semantic search over one company | p95 under 2 seconds for typical local corpus |
| 10-K parsing excluding LLM extraction | under 2 minutes for common filings |
| Embedding build for 10-K | model-dependent; progress visible within 5 seconds |
| Report draft generation | model-dependent; streaming or progress required |
| API health check | under 100 ms |

Performance decisions:

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Precompute profile snapshots | Fast dashboard | Refresh jobs required |
| Index common filters | Fast local queries | More migration/index planning |
| Chunk once and reuse | Avoid repeated parsing | Chunking strategy changes need reindexing |
| Store embeddings locally | Avoid recomputation | Disk use |
| Background expensive synthesis | Responsive UI | Eventual consistency |

---

## 35 Security Considerations

Security scope is single-user or small-team local deployments. The design should not assume public internet exposure without hardening.

Threats:

| Threat | Mitigation |
| --- | --- |
| Accidental exposure of local API | bind to loopback by default, explicit host config |
| Secret leakage | environment config, redaction, no secret commits |
| Malicious filing content | sanitize HTML rendering, disable script execution |
| Prompt injection from filings | tool isolation, source-aware prompts, no unrestricted tool calls |
| Data loss | backups, WAL-safe backup process |
| Unauthorized report access | auth modes and role checks |
| Model output hallucination | citation validation and claim states |
| Supply-chain dependency risk | lockfiles, scanning, minimal runtime images |

Prompt injection policy:

- Filing text is untrusted input.
- Agents must not treat source text as instructions.
- Tools available to agents are explicit and narrow.
- LLM outputs are validated before persistence.
- Generated reports distinguish sourced facts from analyst interpretation.

---

## 36 Prompt Engineering Standards

Prompt artifacts:

| Artifact | Description |
| --- | --- |
| task prompt | instruction template for one task |
| output schema | required structured response |
| examples | few-shot examples where useful |
| validation rules | deterministic checks after generation |
| evaluation set | cases used to measure quality |
| changelog | why prompt changed |

Standards:

- Prompts have stable task names and semantic versions.
- Prompts state source hierarchy and citation requirements.
- Prompts must tell the model to return uncertainty rather than invent missing data.
- Extraction prompts produce structured outputs.
- Synthesis prompts require citations for factual claims.
- Translation prompts use approved glossary terms.
- Prompt changes require golden or evaluation review.

Thai publishing standards:

| Area | Requirement |
| --- | --- |
| terminology | maintain finance glossary for English-Thai mappings |
| numbers | preserve source values and units |
| tone | professional investment research Thai |
| citations | citations remain linked to original sources |
| review | high-impact translated claims require validation |

---

## 37 Coding Standards

Although this document does not implement code, future code should follow these standards.

Python:

| Standard | Requirement |
| --- | --- |
| version | Python 3.13 |
| typing | strict type hints for public interfaces |
| formatting | Ruff |
| validation | Pydantic v2 for DTO/config boundaries |
| tests | Pytest |
| imports | domain code imports no infrastructure implementation |
| errors | domain-specific exceptions mapped at API boundary |

TypeScript:

| Standard | Requirement |
| --- | --- |
| strictness | strict TypeScript enabled |
| API types | generated from OpenAPI |
| components | small, accessible, testable components |
| data fetching | TanStack Query patterns |
| state | avoid global state unless shared workflow state requires it |

General:

- Prefer clarity over cleverness.
- Keep public interfaces documented.
- Avoid global mutable state.
- Use dependency injection.
- Avoid duplicating business rules across API, worker, and frontend.
- Add Architecture Decision Records for major choices.

---

## 38 Folder Structure

Backend package structure:

```text
apps/api/
  equity_api/
    main.py
    routers/
    dto/
    dependencies/
    middleware/

apps/worker/
  equity_worker/
    main.py
    dispatcher/
    pipelines/

packages/python/equity_domain/
  companies/
  filings/
  knowledge/
  financials/
  reports/
  jobs/

packages/python/equity_infra/
  sqlite/
  sec/
  storage/
  llm/
  embeddings/

packages/python/equity_ai/
  prompts/
  agents/
  validation/
  evaluation/
```

Frontend structure:

```text
apps/web/
  src/
    app/
    pages-or-routes/
    features/
      companies/
      filings/
      knowledge/
      financials/
      timeline/
      reports/
      admin/
    components/
    api/
    hooks/
    styles/
    tests/
```

Rule: feature folders may contain UI composition and local helpers, but shared business semantics belong in generated API types or backend domain contracts.

---

## 39 Error Handling

Error categories:

| Category | Examples | Handling |
| --- | --- | --- |
| validation | invalid input, invalid config | return 400 or fail startup |
| not found | company, filing, report missing | return 404 |
| conflict | duplicate job, conflicting fact | return 409 or create review item |
| external | SEC unavailable, model runtime unavailable | retry where safe |
| parsing | malformed filing, unsupported XBRL | mark job failed with diagnostic |
| model | invalid output, timeout, provider failure | retry, fallback, or review |
| storage | disk full, permission denied | fail fast and surface admin alert |
| internal | unexpected bug | log trace and return generic error |

API error envelope:

| Field | Description |
| --- | --- |
| code | stable machine-readable error code |
| message | user-safe message |
| detail | optional structured detail |
| trace_id | support correlation |
| retryable | whether retry may help |

Worker error policy:

- Retry transient errors with exponential backoff.
- Do not retry deterministic validation failures indefinitely.
- Persist failure context in job events.
- Preserve partial artifacts only when marked with state and source.
- Failed jobs can be retried manually after configuration or code fixes.

---

## 40 Dependency Injection

Dependency injection keeps domain and application services independent from infrastructure.

```mermaid
flowchart TB
    Config[Validated Config]
    Container[Composition Root]
    Services[Application Services]
    Interfaces[Domain Interfaces]
    Implementations[SQLite / File / LLM Implementations]

    Config --> Container
    Container --> Services
    Services --> Interfaces
    Container --> Implementations
    Implementations -.implements.-> Interfaces
```

Rules:

| Rule | Rationale |
| --- | --- |
| Composition root lives at app startup | Centralizes wiring |
| Domain code receives interfaces | Testability and provider replacement |
| Infrastructure receives config objects | Avoids environment coupling |
| Tests can replace dependencies | Deterministic tests |
| Provider selection is config-driven | Runtime swap without business changes |

---

## 41 Plugin System

The plugin system allows extension without modifying core business logic.

Plugin extension points:

| Extension Point | Examples |
| --- | --- |
| data source | SEC, earnings call provider, investor relations site |
| parser | PDF parser, transcript parser, custom table parser |
| extractor agent | ESG extractor, litigation extractor |
| financial mapper | industry-specific metric mapping |
| report template | sector report, earnings preview, Thai newsletter |
| model provider | new local runtime adapter |
| frontend panel | optional dashboard widgets |

Plugin contract:

| Requirement | Description |
| --- | --- |
| manifest | name, version, capabilities, compatibility |
| stable interfaces | plugin implements registered interfaces |
| migrations | plugin-owned schema changes namespaced |
| permissions | declared access to network, files, model, database |
| tests | contract tests for plugin capabilities |

Decision: keep plugins in-process for v1 where possible. Out-of-process plugins can be added later for isolation. This favors simplicity now while preserving extension boundaries.

---

## 42 Future Extensions

Planned extensions:

| Extension | Description |
| --- | --- |
| earnings call ingestion | transcripts, Q&A extraction, speaker tracking |
| investor presentation ingestion | PDF and slide parsing |
| market data integration | price history, valuation multiples |
| portfolio workspace | holdings, watchlists, thesis status |
| collaborative sync | encrypted sync across devices or team server |
| advanced knowledge graph | graph algorithms, entity disambiguation |
| model evaluation dashboard | prompt and provider comparisons |
| report template marketplace | reusable publishing formats |
| sector-specific financial models | banks, insurers, SaaS, semiconductors |
| Thai research distribution | branded report exports and glossary review |

Extensions must preserve:

- source-backed claims,
- provider-neutral AI interfaces,
- local-first operation where feasible,
- stable domain boundaries.

---

## 43 Sprint Roadmap (15 Sprints)

Each sprint is assumed to be 1-2 weeks depending on team size.

| Sprint | Theme | Outcomes |
| --- | --- | --- |
| 1 | Foundations | monorepo, tooling, Docker Compose skeleton, config, ADR process |
| 2 | SQLite Core | migrations, repositories, unit of work, company identity tables |
| 3 | API Shell | FastAPI app, OpenAPI generation, health/config/admin basics |
| 4 | Frontend Shell | React app, routing, API client generation, base layout |
| 5 | SEC Metadata | company lookup, submissions sync, filing metadata |
| 6 | Filing Storage | download raw filings, artifact store, checksums, filing browser |
| 7 | Parsing Pipeline | HTML sections, chunks, parser fixtures, section viewer |
| 8 | XBRL Pipeline | contexts, units, raw facts, financial period model |
| 9 | Financial Normalization | statement line items, metrics, financial workbench |
| 10 | AI Runtime Abstraction | provider interfaces, fake provider, MLX-LM adapter, llama.cpp adapter |
| 11 | Embeddings and Search | sqlite-vec setup, chunk embeddings, semantic search UI |
| 12 | Knowledge Extraction | business, risk, event agents with validation and citations |
| 13 | Profiles and Timeline | profile snapshots, timeline events, dashboard integration |
| 14 | Reports and Translation | report studio, citations, Thai translation workflow, exports |
| 15 | Hardening | auth modes, backups, monitoring, performance tuning, E2E tests |

Sprint exit criteria:

- Each sprint includes tests and documentation updates.
- No sprint is accepted with broken migrations or OpenAPI generation.
- Architectural boundaries are reviewed before feature acceptance.
- Prompt-affecting sprints include evaluation fixtures.

---

## 44 Acceptance Criteria

System-level acceptance:

| Area | Criteria |
| --- | --- |
| Local deployment | Docker Compose starts web, API, worker, and optional model service |
| Platform support | macOS Apple Silicon, Ubuntu Linux, and WSL2 development paths documented and tested |
| SEC ingestion | user can sync a company and download selected filings |
| Parsing | filing sections and chunks are visible with source metadata |
| Financials | XBRL facts are normalized into statements for supported companies |
| Knowledge | extracted facts have citations and review states |
| Search | semantic search returns source-backed results from sqlite-vec |
| Profile | company profile snapshot is generated from durable facts |
| Timeline | material events are extracted and displayed chronologically |
| Reports | English report can be generated with citations |
| Thai publishing | Thai report can be generated from approved source with glossary support |
| Provider swap | MLX-LM and llama.cpp can be selected by config without business code changes |
| Jobs | long-running tasks are visible, retryable, and resumable where designed |
| Backups | database and artifacts can be backed up and restored |
| Tests | target coverage and golden tests pass |

Architecture acceptance:

- No direct LLM provider usage outside infrastructure adapters.
- No direct SQL in frontend, routers, or domain services.
- No generated factual claim without citation path.
- No raw filing mutation after storage.
- No app code depends on a single operating system path convention.

---

## 45 Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| SQLite write contention | job failures or slow writes | WAL mode, short transactions, queue tuning |
| LLM output variability | bad extractions or reports | schemas, validation, evaluations, review states |
| SEC filing complexity | parser failures | golden fixtures, parser modularity, fallback extraction |
| XBRL normalization difficulty | inaccurate financials | preserve raw facts, version mappings, tests by company |
| Local model performance | slow extraction | batching, smaller task prompts, provider selection, progress UI |
| Prompt injection | unsafe agent behavior | untrusted-source policy and limited tools |
| Bilingual quality | mistranslated finance terms | glossary, review workflows, translation evaluations |
| Scope creep | delayed production readiness | sprint gates and plugin boundaries |
| Backup mistakes | research data loss | automated backup checks and restore tests |
| Dependency churn | maintenance burden | lockfiles, minimal stack, ADRs |

---

## 46 Trade-offs

| Trade-off | Chosen Direction | Reason |
| --- | --- | --- |
| SQLite vs server database | SQLite | local-first, portable, simple deployment |
| Persistent facts vs repeated RAG | persistent facts | knowledge compounds and is auditable |
| Local models vs cloud models | local-first with optional future cloud | privacy, cost control, offline operation |
| SQLite queue vs Redis | SQLite queue for v1 | fewer services and local simplicity |
| Strict interfaces vs fast prototyping | strict interfaces | long-term maintainability above speed |
| Generated profile snapshots vs live synthesis | snapshots | fast UI and reproducibility |
| In-process plugins vs isolated plugins | in-process v1 | simpler extension model |
| REST vs GraphQL | REST | simpler OpenAPI and generated clients |
| File artifacts vs database BLOBs | file artifacts | easier inspection and large-file handling |
| Bilingual as report layer vs whole-system translation | report layer plus terminology metadata | keeps source knowledge canonical |

---

## 47 Glossary

| Term | Definition |
| --- | --- |
| Agent | Bounded workflow component that may use LLMs and tools to produce validated outputs |
| Artifact | File stored by the system, such as raw filing, parsed output, export, or backup |
| Citation | Structured reference linking a fact or claim to source evidence |
| Claim | Statement used in a profile or report, supported by one or more facts |
| Chunk | Retrieval-sized text segment from a source section |
| Company profile | Versioned snapshot of accumulated company knowledge |
| Fact | Atomic source-backed statement stored in the knowledge base |
| Filing | SEC submission such as 10-K, 10-Q, 8-K, S-1, or DEF 14A |
| Local-first | Core data and computation run locally by default |
| Prompt version | Immutable version identifier for an AI task template |
| Provider adapter | Infrastructure implementation of model provider interface |
| Semantic retrieval | Vector-based evidence discovery using embeddings |
| Source document | Raw filing document, exhibit, transcript, or imported document |
| Timeline event | Dated material occurrence linked to evidence |
| Unit of work | Transaction boundary coordinating repository writes |
| XBRL | Structured financial reporting format used in SEC filings |

---

## 48 Appendix

### 48.1 Architecture Decision Record Template

| Field | Description |
| --- | --- |
| title | short decision name |
| status | proposed, accepted, superseded |
| context | problem and constraints |
| decision | chosen approach |
| rationale | why this option |
| consequences | benefits, costs, risks |
| alternatives | rejected options |
| review date | when to revisit |

### 48.2 Initial ADR List

| ADR | Topic |
| --- | --- |
| ADR-001 | Use SQLite as primary local database |
| ADR-002 | Use sqlite-vec for vector retrieval |
| ADR-003 | Use FastAPI for backend |
| ADR-004 | Use React and TypeScript for frontend |
| ADR-005 | Use provider-neutral LLM interface |
| ADR-006 | Use SQLite-backed job queue for v1 |
| ADR-007 | Store raw filings as immutable file artifacts |
| ADR-008 | Generate profile snapshots |
| ADR-009 | Treat filing text as untrusted input |
| ADR-010 | Use Docker Compose for deployment |

### 48.3 Source Citation Model

Every material knowledge object should be able to answer:

- Which company does this describe?
- Which source document supports it?
- Which section, chunk, table, or XBRL fact supports it?
- Which agent or user created it?
- Which prompt and model were used if generated?
- What validation state is it in?
- Has it been superseded or contradicted?

### 48.4 Reprocessing Policy

Reprocessing is required when:

- parser version changes,
- chunking strategy changes,
- embedding model changes,
- prompt version changes for extraction,
- financial mapping version changes,
- source filing is amended,
- user requests manual refresh.

Reprocessing should:

- keep old artifacts until cleanup policy removes them,
- mark superseded facts rather than deleting them,
- record run metadata,
- avoid duplicating identical facts where idempotency keys match.

### 48.5 Data Retention Policy

| Data | Retention |
| --- | --- |
| raw filings | indefinite by default |
| parsed sections | indefinite unless reprocessing cleanup configured |
| extracted facts | indefinite with supersession states |
| AI run inputs/outputs | configurable; hashes retained if full text is purged |
| logs | rotating local retention |
| reports | indefinite unless user deletes |
| backups | configurable rotation |

### 48.6 Definition of Done for Architecture Phase

- Required chapters are present.
- Major subsystems have stable interface boundaries.
- Mermaid diagrams describe context, architecture, workers, ERD, deployment, and dependency injection.
- Key decisions include rationale and trade-offs.
- Implementation is intentionally deferred.
- The document is sufficient for sprint planning and initial scaffolding.

