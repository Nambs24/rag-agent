CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS rag (
    profile_id UUID PRIMARY KEY,
    file_name TEXT,
    content TEXT,
    embedding VECTOR(768),
    date_uploaded TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);