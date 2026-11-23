import json
import time
from dataclasses import dataclass
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .jobs import Job

MAX_RESPONSE_BYTES = 16 * 1024 * 1024


class SourceError(Exception):
    pass


@dataclass(frozen=True)
class Board:
    provider: str
    slug: str
    employer: str
    endpoint: str


BOARDS = {
    "greenhouse": Board(
        "greenhouse", "anthropic", "Anthropic",
        "https://boards-api.greenhouse.io/v1/boards/anthropic/jobs",
    ),
    "ashby": Board(
        "ashby", "openai", "OpenAI",
        "https://api.ashbyhq.com/posting-api/job-board/openai",
    ),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_feed(endpoint: str):
    opener = build_opener(NoRedirect())
    request = Request(endpoint, headers={"Accept": "application/json", "User-Agent": "CareerOS/0.1"})
    for attempt in range(2):
        try:
            with opener.open(request, timeout=12) as response:
                raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise SourceError("response_too_large")
            try:
                return json.loads(raw)
            except (UnicodeError, ValueError):
                raise SourceError("invalid_json") from None
        except HTTPError as error:
            code = error.code
            retry_after = error.headers.get("Retry-After")
            error.close()
            if attempt or code not in {429, 500, 502, 503, 504}:
                raise SourceError(f"http_{code}") from None
            delay = int(retry_after) if retry_after and retry_after.isascii() and (
                len(retry_after) <= 2 and retry_after.isdecimal()
            ) else None
            if retry_after and (delay is None or delay > 5):
                raise SourceError(f"http_{code}") from None
            time.sleep(max(1, delay or 0))
        except (OSError, URLError):
            if attempt:
                raise SourceError("network_error") from None
            time.sleep(1)


def required_text(value):
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise SourceError("invalid_text")
    return value.strip()


def timestamp(value):
    if value is None:
        return None
    try:
        date = datetime.fromisoformat(required_text(value))
        if date.utcoffset() is not None:
            return date
    except ValueError:
        pass
    raise SourceError("invalid_timestamp")


def posting_url(value):
    url = required_text(value)
    try:
        parts = urlsplit(url)
        if (
            parts.scheme == "https" and parts.hostname and parts.username is None
            and parts.port in {None, 443} and "\\" not in url
            and not any(ord(char) <= 32 or ord(char) == 127 for char in url)
        ):
            return parts._replace(fragment="").geturl()
    except ValueError:
        pass
    raise SourceError("invalid_posting_url")


def normalize(board: Board, payload) -> list[Job]:
    if not isinstance(payload, dict) or not isinstance(payload.get("jobs"), list):
        raise SourceError("invalid_feed")
    rows = payload["jobs"]
    if board.provider == "greenhouse":
        meta = payload.get("meta")
        if not isinstance(meta, dict) or type(meta.get("total")) is not int or meta["total"] != len(rows):
            raise SourceError("incomplete_feed")

    jobs = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise SourceError("invalid_posting")
        if board.provider == "greenhouse":
            if type(row.get("id")) is not int or row["id"] <= 0:
                raise SourceError("invalid_posting_id")
            native_id = str(row["id"])
            url = posting_url(row.get("absolute_url"))
            location = row.get("location")
            if location is not None and not isinstance(location, dict):
                raise SourceError("invalid_location")
            location = location.get("name") if location else None
            published = None
            updated = timestamp(row.get("updated_at"))
        elif board.provider == "ashby":
            if type(row.get("isListed")) is not bool:
                raise SourceError("invalid_listing_status")
            if not row["isListed"]:
                continue
            url = posting_url(row.get("jobUrl"))
            parts = urlsplit(url)
            path = parts.path.strip("/").split("/")
            if (
                parts.hostname != "jobs.ashbyhq.com" or len(path) != 2
                or path[0].casefold() != board.slug.casefold()
            ):
                raise SourceError("invalid_board_url")
            native_id = required_text(path[1])
            location = row.get("location")
            published = timestamp(row.get("publishedAt"))
            updated = None
        else:
            raise SourceError("unsupported_provider")

        if native_id in seen:
            raise SourceError("duplicate_posting_id")
        seen.add(native_id)
        jobs.append(Job(
            board.provider, board.slug, native_id, board.employer,
            required_text(row.get("title")), required_text(location) if location else None,
            url, published, updated,
        ))
    return jobs
