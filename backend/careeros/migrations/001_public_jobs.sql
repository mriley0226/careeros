CREATE TABLE job_postings (
    provider text NOT NULL,
    board text NOT NULL,
    native_id text NOT NULL,
    employer text NOT NULL,
    title text NOT NULL,
    location text,
    canonical_url text NOT NULL,
    source_published_at timestamptz,
    source_updated_at timestamptz,
    first_seen_at timestamptz NOT NULL,
    last_seen_at timestamptz NOT NULL,
    closed_at timestamptz,
    PRIMARY KEY (provider, board, native_id),
    CHECK (last_seen_at >= first_seen_at)
);

CREATE INDEX job_postings_first_seen_idx ON job_postings (first_seen_at DESC);
