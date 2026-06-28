CREATE TABLE IF NOT EXISTS filings (
    id INTEGER PRIMARY KEY,
    company_id INTEGER NOT NULL,
    accession_number TEXT NOT NULL,
    form_type TEXT NOT NULL,
    filed_at TEXT NOT NULL,
    period_end TEXT,
    primary_document TEXT NOT NULL,
    is_amendment INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'metadata_synced',
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    UNIQUE (company_id, accession_number),
    CHECK (accession_number <> ''),
    CHECK (form_type <> ''),
    CHECK (primary_document <> ''),
    CHECK (is_amendment IN (0, 1)),
    CHECK (status <> '')
);

CREATE INDEX IF NOT EXISTS idx_filings_company_id
ON filings(company_id);

CREATE INDEX IF NOT EXISTS idx_filings_company_form_filed
ON filings(company_id, form_type, filed_at);

