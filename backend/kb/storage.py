from __future__ import annotations

from pathlib import Path

from kb.config import settings
from kb.models import SourceMetadata


# --- Raw source helpers ---

def raw_source_dir(source_id: str) -> Path:
    return settings.knowledge_base_dir / "raw" / source_id


def write_raw_source(source_id: str, text: str, metadata: SourceMetadata) -> None:
    d = raw_source_dir(source_id)
    d.mkdir(parents=True, exist_ok=True)
    (d / "original.md").write_text(text, encoding="utf-8")
    (d / "metadata.json").write_text(metadata.model_dump_json(indent=2), encoding="utf-8")


def read_raw_source(source_id: str) -> str:
    return (raw_source_dir(source_id) / "original.md").read_text(encoding="utf-8")


def read_source_metadata(source_id: str) -> SourceMetadata:
    data = (raw_source_dir(source_id) / "metadata.json").read_text(encoding="utf-8")
    return SourceMetadata.model_validate_json(data)


# --- Wiki page helpers ---

def _wiki_path(relative_path: str) -> Path:
    # Resolve against wiki/ — callers pass paths like "concepts/machine-learning.md"
    return settings.knowledge_base_dir / "wiki" / relative_path


def write_wiki_page(relative_path: str, content: str) -> None:
    path = _wiki_path(relative_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def read_wiki_page(relative_path: str) -> str:
    path = _wiki_path(relative_path)
    if not path.exists():
        raise FileNotFoundError(f"Wiki page not found: {relative_path}")
    return path.read_text(encoding="utf-8")


def read_index() -> str:
    return (_wiki_path("index.md")).read_text(encoding="utf-8")


def write_index(content: str) -> None:
    _wiki_path("index.md").write_text(content, encoding="utf-8")


def append_to_log(entry: str) -> None:
    """Append a timestamped entry to log.md. Entry should be a markdown block."""
    with _wiki_path("log.md").open("a", encoding="utf-8") as f:
        f.write(f"\n{entry}\n")
