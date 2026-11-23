from datetime import datetime

import psycopg
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from .db import connect
from .jobs import list_jobs

app = FastAPI(title="CareerOS", version="0.1.0")


class Posting(BaseModel):
    provider: str
    board: str
    native_id: str
    employer: str
    title: str
    location: str | None
    canonical_url: str
    source_published_at: datetime | None
    source_updated_at: datetime | None
    first_seen_at: datetime
    last_seen_at: datetime
    closed_at: datetime | None


class PostingPage(BaseModel):
    jobs: list[Posting]
    next_offset: int | None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        with connect() as connection:
            connection.execute("SELECT 1 FROM job_postings LIMIT 1")
    except psycopg.Error:
        raise HTTPException(503, "Database unavailable or migrations incomplete") from None
    return {"status": "ready"}


@app.get("/jobs", response_model=PostingPage)
def jobs(
    q: str = Query(default="", max_length=120, pattern="^[^\\x00]*$"),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=100_000),
):
    try:
        with connect() as connection:
            rows = list_jobs(connection, q.strip(), limit + 1, offset)
    except psycopg.Error:
        raise HTTPException(503, "Job data unavailable") from None
    next_offset = offset + limit
    return {
        "jobs": rows[:limit],
        "next_offset": next_offset if len(rows) > limit and next_offset <= 100_000 else None,
    }
