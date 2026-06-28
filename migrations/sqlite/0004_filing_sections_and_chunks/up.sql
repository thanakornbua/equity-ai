CREATE TABLE IF NOT EXISTS filing_sections (
    id INTEGER PRIMARY KEY,
    filing_id INTEGER NOT NULL,
    parent_id INTEGER,
    canonical_name TEXT,
    heading TEXT NOT NULL,
    sequence INTEGER NOT NULL,
    source_location TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (filing_id) REFERENCES filings(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_id) REFERENCES filing_sections(id) ON DELETE CASCADE,
    CHECK (heading <> ''),
    CHECK (sequence >= 0)
);

CREATE INDEX IF NOT EXISTS idx_filing_sections_filing_id
ON filing_sections(filing_id);

CREATE INDEX IF NOT EXISTS idx_filing_sections_parent_id
ON filing_sections(parent_id);

CREATE TABLE IF NOT EXISTS source_chunks (
    id INTEGER PRIMARY KEY,
    section_id INTEGER NOT NULL,
    chunk_index INTEGER NOT NULL,
    text TEXT NOT NULL,
    token_count INTEGER NOT NULL DEFAULT 0,
    source_location TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (section_id) REFERENCES filing_sections(id) ON DELETE CASCADE,
    UNIQUE (section_id, chunk_index),
    CHECK (chunk_index >= 0),
    CHECK (token_count >= 0)
);

CREATE INDEX IF NOT EXISTS idx_source_chunks_section_id
ON source_chunks(section_id);
