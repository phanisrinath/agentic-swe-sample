"""SQLite persistence (SPEC §6.3, §7).

One table, one file. Each call opens its own short-lived connection, so the
store is safe to use from the server's request threads (TD-003).
"""

import sqlite3
from datetime import datetime, timezone

_SCHEMA = """
CREATE TABLE IF NOT EXISTS urls (
    code       TEXT PRIMARY KEY,
    url        TEXT NOT NULL,
    created_at TEXT NOT NULL
)
"""


def init_db(path):
    """Create the urls table if it doesn't exist."""
    with sqlite3.connect(path) as conn:
        conn.execute(_SCHEMA)
        conn.commit()


def insert_url(path, code, url):
    """Insert one row. Raises sqlite3.IntegrityError on a code collision."""
    created_at = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(path) as conn:
        conn.execute(
            "INSERT INTO urls (code, url, created_at) VALUES (?, ?, ?)",
            (code, url, created_at),
        )
        conn.commit()


def lookup_url(path, code):
    """Return the stored URL for a code, or None if there's no such code."""
    with sqlite3.connect(path) as conn:
        row = conn.execute("SELECT url FROM urls WHERE code = ?", (code,)).fetchone()
    return row[0] if row else None
