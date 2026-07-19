from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel

from kb import db, storage
from kb.models import SourceMetadata, SourceRecord

router = APIRouter()


class IngestRequest(BaseModel):
    title: str = ""  # optional; defaults to empty string so callers skip the null check
    text: str


@router.post("/sources", response_model=SourceRecord, status_code=201)
def create_source(body: IngestRequest) -> SourceRecord:
    source_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    content_hash = hashlib.sha256(body.text.encode()).hexdigest()

    metadata = SourceMetadata(
        id=source_id,
        title=body.title,
        added_at=now,
        tags=[],
        content_hash=content_hash,
    )
    storage.write_raw_source(source_id, body.text, metadata)

    record = SourceRecord(
        id=source_id,
        title=body.title,
        added_at=now,
        content_hash=content_hash,
        compiled_at=None,
    )
    db.insert_source(record)

    return record


@router.get("/sources", response_model=list[SourceRecord])
def get_sources() -> list[SourceRecord]:
    return db.list_sources()
