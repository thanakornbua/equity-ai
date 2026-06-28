CREATE TABLE IF NOT EXISTS source_documents (
    id INTEGER PRIMARY KEY,
    filing_id INTEGER NOT NULL,
    document_type TEXT NOT NULL,
    path TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    mime_type TEXT,
    source_url TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (filing_id) REFERENCES filings(id) ON DELETE CASCADE,
    UNIQUE (filing_id, path),
    CHECK (document_type <> ''),
    CHECK (path <> ''),
    CHECK (sha256 <> '')
);

CREATE INDEX IF NOT EXISTS idx_source_documents_filing_id
ON source_documents(filing_id);
