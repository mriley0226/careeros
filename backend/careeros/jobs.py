from dataclasses import asdict, dataclass
from datetime import datetime


@dataclass(frozen=True)
class Job:
    provider: str
    board: str
    native_id: str
    employer: str
    title: str
    location: str | None
    canonical_url: str
    source_published_at: datetime | None = None
    source_updated_at: datetime | None = None


def save_jobs(connection, jobs: list[Job], observed_at: datetime):
    with connection.cursor() as cursor:
        cursor.executemany("""
            INSERT INTO job_postings (
                provider, board, native_id, employer, title, location, canonical_url,
                source_published_at, source_updated_at, first_seen_at, last_seen_at
            ) VALUES (
                %(provider)s, %(board)s, %(native_id)s, %(employer)s, %(title)s,
                %(location)s, %(canonical_url)s, %(source_published_at)s,
                %(source_updated_at)s, %(observed_at)s, %(observed_at)s
            )
            ON CONFLICT (provider, board, native_id) DO UPDATE SET
                first_seen_at = LEAST(job_postings.first_seen_at, EXCLUDED.first_seen_at),
                last_seen_at = GREATEST(job_postings.last_seen_at, EXCLUDED.last_seen_at),
                employer = CASE WHEN EXCLUDED.last_seen_at >= job_postings.last_seen_at
                    THEN EXCLUDED.employer ELSE job_postings.employer END,
                title = CASE WHEN EXCLUDED.last_seen_at >= job_postings.last_seen_at
                    THEN EXCLUDED.title ELSE job_postings.title END,
                location = CASE WHEN EXCLUDED.last_seen_at >= job_postings.last_seen_at
                    THEN EXCLUDED.location ELSE job_postings.location END,
                canonical_url = CASE WHEN EXCLUDED.last_seen_at >= job_postings.last_seen_at
                    THEN EXCLUDED.canonical_url ELSE job_postings.canonical_url END,
                source_published_at = CASE WHEN EXCLUDED.last_seen_at >= job_postings.last_seen_at
                    THEN EXCLUDED.source_published_at ELSE job_postings.source_published_at END,
                source_updated_at = CASE WHEN EXCLUDED.last_seen_at >= job_postings.last_seen_at
                    THEN EXCLUDED.source_updated_at ELSE job_postings.source_updated_at END
        """, [dict(asdict(job), observed_at=observed_at) for job in sorted(jobs, key=lambda job: job.native_id)])


def list_jobs(connection, query: str, limit: int, offset: int):
    return connection.execute("""
        SELECT provider, board, native_id, employer, title, location, canonical_url,
               source_published_at, source_updated_at, first_seen_at, last_seen_at, closed_at
        FROM job_postings
        WHERE %s = '' OR strpos(lower(title), lower(%s)) > 0
            OR strpos(lower(employer), lower(%s)) > 0
            OR strpos(lower(location), lower(%s)) > 0
        ORDER BY first_seen_at DESC, employer, title, provider, board, native_id
        LIMIT %s OFFSET %s
    """, (query, query, query, query, limit, offset)).fetchall()
