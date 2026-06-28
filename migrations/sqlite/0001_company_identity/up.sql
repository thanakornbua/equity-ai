CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY,
    cik TEXT NOT NULL UNIQUE,
    legal_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    CHECK (length(cik) = 10),
    CHECK (legal_name <> '')
);

CREATE TABLE IF NOT EXISTS company_aliases (
    id INTEGER PRIMARY KEY,
    company_id INTEGER NOT NULL,
    alias TEXT NOT NULL,
    alias_type TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    UNIQUE (company_id, alias, alias_type),
    CHECK (alias <> ''),
    CHECK (alias_type <> '')
);

CREATE TABLE IF NOT EXISTS securities (
    id INTEGER PRIMARY KEY,
    company_id INTEGER NOT NULL,
    ticker TEXT NOT NULL,
    exchange TEXT NOT NULL,
    security_type TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    UNIQUE (ticker, exchange, security_type),
    CHECK (ticker <> ''),
    CHECK (exchange <> ''),
    CHECK (security_type <> ''),
    CHECK (active IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_company_aliases_company_id
ON company_aliases(company_id);

CREATE INDEX IF NOT EXISTS idx_securities_company_id
ON securities(company_id);

CREATE INDEX IF NOT EXISTS idx_securities_ticker
ON securities(ticker);

