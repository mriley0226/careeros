import json
import os
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen
from uuid import uuid4

import pytest

from careeros.db import connect, migrate
from careeros.jobs import save_jobs
from careeros.sources import Board, normalize


@pytest.fixture
def stack():
    web, api = os.environ.get("TEST_WEB_URL"), os.environ.get("TEST_API_URL")
    if not web or not api:
        pytest.skip("Run the Compose test service for the stack test")
    return web, api


def read_url(url):
    with urlopen(url, timeout=10) as response:
        return response.read().decode()


def test_clean_stack_runs_migration_and_renders_persisted_job(stack):
    web, api = stack
    migrate()
    assert json.loads(read_url(api + "/health")) == {"status": "ok"}
    assert json.loads(read_url(api + "/ready")) == {"status": "ready"}
    with pytest.raises(HTTPError) as invalid:
        read_url(api + "/jobs?limit=0")
    assert invalid.value.code == 422
    invalid.value.close()

    board = Board("greenhouse", f"fixture-{uuid4()}", "Fixture Employer", "https://example.com")
    title = f"Fixture Product Manager {board.slug}"
    with_query = urlencode({"q": title})
    first_seen = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
    last_seen = first_seen + timedelta(hours=1)
    [job] = normalize(board, {"meta": {"total": 1}, "jobs": [{
        "id": 1, "title": title, "absolute_url": "https://example.com/fixture",
        "location": {"name": "DC"}, "updated_at": first_seen.isoformat(),
    }]})
    try:
        with connect() as connection:
            save_jobs(connection, [job], first_seen)
        with connect() as connection:
            save_jobs(connection, [job], last_seen)
        with connect() as connection:
            save_jobs(connection, [replace(job, title="Out of order")], first_seen - timedelta(hours=1))
        payload = json.loads(read_url(api + "/jobs?" + with_query))
        assert payload["next_offset"] is None
        [stored] = payload["jobs"]
        assert datetime.fromisoformat(stored["first_seen_at"]) == first_seen - timedelta(hours=1)
        assert datetime.fromisoformat(stored["last_seen_at"]) == last_seen
        assert stored["source_published_at"] is None
        assert stored["closed_at"] is None
        with connect() as connection:
            assert connection.execute(
                "SELECT count(*) AS count FROM job_postings WHERE board = %s", (board.slug,)
            ).fetchone()["count"] == 1
        html = read_url(web + "/?" + with_query)
        assert title in html
        assert "Source update" in html and "First seen" in html and "Source publication" not in html
        assert "No postings match your search" in read_url(web + "/?q=unmatched-fixture-result")
    finally:
        with connect() as connection:
            connection.execute("DELETE FROM job_postings WHERE provider = %s AND board = %s",
                               (board.provider, board.slug))
