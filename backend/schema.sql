CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    hourly_rate NUMERIC(10, 2) NOT NULL DEFAULT 25.00,
    -- shortcut: stored plaintext locally; encrypt with KMS/Fernet before multi-tenant deployment.
    gmail_refresh_token TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS projects (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    client_email TEXT,
    raw_contract_text TEXT NOT NULL,
    ledger_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    confirmed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS clauses (
    id SERIAL PRIMARY KEY,
    project_id INT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    clause_ref TEXT NOT NULL,
    category TEXT NOT NULL,
    text TEXT NOT NULL,
    embedding vector(384),
    tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED
);

-- shortcut: exact cosine scan per project; add HNSW index if a project exceeds thousands of clauses.
CREATE INDEX IF NOT EXISTS idx_clauses_project ON clauses(project_id);
CREATE INDEX IF NOT EXISTS idx_clauses_tsv ON clauses USING GIN(tsv);

CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    project_id INT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    source TEXT NOT NULL DEFAULT 'paste',
    external_id TEXT,
    sender TEXT,
    body_redacted TEXT NOT NULL,
    verdict TEXT NOT NULL,
    confidence REAL NOT NULL,
    cited_clause_ref TEXT,
    cited_quote TEXT,
    rationale TEXT,
    verified BOOLEAN NOT NULL DEFAULT FALSE,
    est_hours_min REAL,
    est_hours_max REAL,
    est_price NUMERIC(10, 2),
    draft_reply TEXT,
    draft_change_order TEXT,
    tone TEXT NOT NULL DEFAULT 'warm',
    dismissed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_messages_project_ext
    ON messages(project_id, external_id)
    WHERE external_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_messages_project ON messages(project_id, created_at DESC);

CREATE TABLE IF NOT EXISTS past_tasks (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    actual_hours REAL NOT NULL,
    embedding vector(384),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_past_tasks_user ON past_tasks(user_id);

CREATE TABLE IF NOT EXISTS llm_logs (
    id SERIAL PRIMARY KEY,
    stage TEXT NOT NULL,
    model TEXT NOT NULL,
    input_tokens INT NOT NULL DEFAULT 0,
    output_tokens INT NOT NULL DEFAULT 0,
    latency_ms INT NOT NULL DEFAULT 0,
    cost_usd NUMERIC(10, 6) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
