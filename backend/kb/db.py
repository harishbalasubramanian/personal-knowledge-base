from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from kb import config
from kb.models import SourceRecord

# Module-level connection — fine for single-user local use.
# _conn_path tracks the active DB path so tests can swap to a temp dir between runs.
_conn: sqlite3.Connection | None = None
_conn_path: Path | None = None


def get_connection() -> sqlite3.Connection:
    global _conn, _conn_path
    db_path = config.settings.knowledge_base_dir / "db" / "catalog.sqlite"
    if _conn is None or _conn_path != db_path:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        _conn = sqlite3.connect(str(db_path), check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _conn_path = db_path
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


def insert_source(record: SourceRecord) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO sources (id, title, added_at, content_hash, compiled_at) VALUES (?, ?, ?, ?, ?)",
        (record.id, record.title, record.added_at.isoformat(), record.content_hash, None),
    )
    conn.commit()


def list_sources() -> list[SourceRecord]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM sources ORDER BY added_at DESC").fetchall()
    return [
        SourceRecord(
            id=row["id"],
            title=row["title"],
            added_at=datetime.fromisoformat(row["added_at"]),
            content_hash=row["content_hash"],
            compiled_at=datetime.fromisoformat(row["compiled_at"]) if row["compiled_at"] else None,
        )
        for row in rows
    ]
