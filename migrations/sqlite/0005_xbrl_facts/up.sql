CREATE TABLE IF NOT EXISTS xbrl_facts (
    id            INTEGER PRIMARY KEY,
    filing_id     INTEGER NOT NULL REFERENCES filings(id) ON DELETE CASCADE,
    taxonomy      TEXT    NOT NULL,
    concept       TEXT    NOT NULL,
    label         TEXT,
    unit          TEXT    NOT NULL,
    value         TEXT    NOT NULL,
    numeric_value REAL,
    period_start  TEXT,
    period_end    TEXT    NOT NULL,
    fiscal_year   INTEGER,
    fiscal_period TEXT,
    frame         TEXT,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS xbrl_facts_filing_id ON xbrl_facts (filing_id);
CREATE INDEX IF NOT EXISTS xbrl_facts_concept   ON xbrl_facts (filing_id, taxonomy, concept);
