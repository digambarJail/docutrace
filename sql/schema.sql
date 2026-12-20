
CREATE TABLE IF NOT EXISTS documents (
    document_id TEXT PRIMARY KEY,
    source TEXT NOT NULL,
    content_sha256 TEXT,
    status TEXT NOT NULL DEFAULT 'ready'
        CHECK (status IN ('processing', 'ready', 'failed', 'deleted')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chunks (
    chunk_id TEXT PRIMARY KEY,

    document_id TEXT NOT NULL
        REFERENCES documents(document_id)
        ON DELETE RESTRICT,

    content TEXT NOT NULL,
    embedding_text TEXT NOT NULL,
    heading_path TEXT[] NOT NULL DEFAULT '{}',

    chunk_index INTEGER NOT NULL,
    token_count INTEGER NOT NULL,

    embedding VECTOR(384) NOT NULL,
    embedding_model TEXT NOT NULL,
    embedding_dimensions INTEGER NOT NULL
        CHECK (embedding_dimensions = 384),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (document_id, chunk_index)
);
