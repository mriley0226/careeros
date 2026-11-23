import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=4, row_factory=dict_row)


def migrate():
    directory = Path(__file__).with_name("migrations")
    with connect() as connection:
        connection.execute("SELECT pg_advisory_xact_lock(43261601)")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (version text PRIMARY KEY)
        """)
        applied = {row["version"] for row in connection.execute("SELECT version FROM schema_migrations")}
        for path in sorted(directory.glob("*.sql")):
            if path.name not in applied:
                connection.execute(path.read_text(encoding="utf-8"))
                connection.execute("INSERT INTO schema_migrations VALUES (%s)", (path.name,))


if __name__ == "__main__":
    migrate()
