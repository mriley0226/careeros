import unittest
from datetime import UTC, datetime
from unittest.mock import patch
from urllib.error import HTTPError

from careeros.sources import BOARDS, SourceError, normalize, read_feed


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.row = {
            "id": 123, "title": "Fixture Product Manager",
            "absolute_url": "https://example.com/job/123#details",
            "location": {"name": "Remote"},
            "updated_at": "2026-11-01T08:00:00Z",
        }

    def test_greenhouse_keeps_updated_separate_from_published(self):
        [job] = normalize(BOARDS["greenhouse"], {"jobs": [self.row], "meta": {"total": 1}})
        self.assertEqual(job.native_id, "123")
        self.assertEqual(job.source_updated_at, datetime(2026, 11, 1, 8, tzinfo=UTC))
        self.assertIsNone(job.source_published_at)
        self.assertEqual(job.canonical_url, "https://example.com/job/123")

    def test_ashby_excludes_unlisted_postings_and_preserves_publication_time(self):
        listed = {
            "isListed": True, "jobUrl": "https://jobs.ashbyhq.com/openai/example-job",
            "title": "Fixture", "publishedAt": "2026-10-01T14:00:00+00:00",
        }
        [job] = normalize(BOARDS["ashby"], {"jobs": [{"isListed": False}, listed]})
        self.assertEqual(job.native_id, "example-job")
        self.assertEqual(job.source_published_at, datetime(2026, 10, 1, 14, tzinfo=UTC))
        self.assertIsNone(job.source_updated_at)
        self.assertIsNone(job.location)

    def test_rejects_incomplete_board(self):
        with self.assertRaisesRegex(SourceError, "incomplete_feed"):
            normalize(BOARDS["greenhouse"], {"jobs": [self.row], "meta": {"total": 2}})

    def test_rejects_duplicate_native_ids(self):
        with self.assertRaisesRegex(SourceError, "duplicate_posting_id"):
            normalize(BOARDS["greenhouse"], {"jobs": [self.row, self.row], "meta": {"total": 2}})

    def test_rejects_unsafe_posting_links(self):
        for url in (
            "javascript:alert(0)", "https://user@example.com/job",
            "https://example.com:81/job", "https://example.com/\x01",
            "https://example.com\\@other.com/job",
        ):
            with self.subTest(url=url), self.assertRaisesRegex(SourceError, "invalid_posting_url"):
                normalize(BOARDS["greenhouse"], {
                    "jobs": [dict(self.row, absolute_url=url)], "meta": {"total": 1},
                })

    def test_rejects_timestamp_without_time_zone(self):
        with self.assertRaisesRegex(SourceError, "invalid_timestamp"):
            normalize(BOARDS["greenhouse"], {
                "jobs": [dict(self.row, updated_at="2026-10-01T14:00:00")], "meta": {"total": 1},
            })

    @patch("careeros.sources.time.sleep")
    @patch("careeros.sources.build_opener")
    def test_retries_transient_http_error_once(self, opener, sleep):
        response = opener.return_value.open.return_value
        response.__enter__.return_value.read.return_value = b'{"jobs":[]}'
        opener.return_value.open.side_effect = [
            HTTPError("https://example.com", 503, "Unavailable", {}, None),
            response,
        ]
        self.assertEqual(read_feed("https://example.com"), {"jobs": []})
        self.assertEqual(opener.return_value.open.call_count, 2)
        sleep.assert_called_once_with(1)

    @patch("careeros.sources.time.sleep")
    @patch("careeros.sources.build_opener")
    def test_leaves_long_rate_limit_cooldown_for_next_run(self, opener, sleep):
        opener.return_value.open.side_effect = HTTPError(
            "https://example.com", 429, "Rate limited", {"Retry-After": "120"}, None,
        )
        with self.assertRaisesRegex(SourceError, "http_429"):
            read_feed("https://example.com")
        self.assertEqual(opener.return_value.open.call_count, 1)
        sleep.assert_not_called()
