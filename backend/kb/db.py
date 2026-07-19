from __future__ import annotations

import sqlite3
from pathlib import Path

from kb.config import settings

# Use row_factory so callers get dict-like rows (row["column"]) instead of positional tuples.
_conn: sqlite3.Connection | None = None


def get_connection() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        db_path = settings.knowledge_base_dir / "db" / "catalog.sqlite"
        db_path.parent.mkdir(parents=True, exist_ok=True)
        _conn = sqlite3.connect(str(db_path), check_same_thread=False)
        _conn.row_factory = sqlite3.Row
    return _conn


def init_db() -> None:
    """Create tables if they don't exist. Safe to call on every startup."""
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
            id           TEXT PRIMARY KEY,
            title        TEXT NOT NULL,
            added_at     TEXT NOT NULL,
            content_hash TEXT NOT NULL,
            compiled_at  TEXT
        );

        CREATE TABLE IF NOT EXISTS wiki_pages (
            path       TEXT PRIMARY KEY,
            type       TEXT NOT NULL,
            title      TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        -- Tracks which sources contributed to which wiki pages.
        CREATE TABLE IF NOT EXISTS source_wiki_links (
            source_id      TEXT NOT NULL REFERENCES sources(id),
            wiki_page_path TEXT NOT NULL REFERENCES wiki_pages(path),
            PRIMARY KEY (source_id, wiki_page_path)
        );
    """)
    conn.commit()
