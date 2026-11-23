import argparse
import json
import sys
from datetime import UTC, datetime

import psycopg

from .db import connect
from .jobs import save_jobs
from .sources import BOARDS, SourceError, normalize, read_feed


def main():
    parser = argparse.ArgumentParser(description="Sync a configured public employer board")
    parser.add_argument("source", choices=BOARDS)
    board = BOARDS[parser.parse_args().source]

    try:
        observed_at = datetime.now(UTC)
        jobs = normalize(board, read_feed(board.endpoint))
        with connect() as connection:
            save_jobs(connection, jobs, observed_at)
    except (SourceError, psycopg.Error) as error:
        reason = str(error) if isinstance(error, SourceError) else "database_error"
        print(json.dumps({"source": board.provider, "board": board.slug, "status": "failed",
                          "reason": reason}), file=sys.stderr)
        return 1

    print(json.dumps({"source": board.provider, "board": board.slug, "status": "ok",
                      "received": len(jobs), "observed_at": observed_at.isoformat()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
