from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


# --- What comes out of SQLite ---

class SourceRecord(BaseModel):
    id: str
    title: str
    added_at: datetime
    content_hash: str
    compiled_at: datetime | None


class WikiPageRecord(BaseModel):
    path: str
    type: Literal["concept", "entity", "summary", "synthesis"]
    title: str
    updated_at: datetime


# --- LLM compile output: one entry per wiki page touched ---

class PageOperation(BaseModel):
    path: str
    action: Literal["create", "update"]
    content: str           # full markdown (create) or appended section (update)
    is_contradiction: bool
    note: str              # LLM reasoning; written to log.md on contradiction


# --- Persisted alongside each raw source ---

class SourceMetadata(BaseModel):
    id: str
    title: str
    added_at: datetime
    tags: list[str]
    content_hash: str
