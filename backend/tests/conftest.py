from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def kb_dir(tmp_path: Path) -> Path:
    """Minimal knowledge-base directory in a temp location."""
    kb = tmp_path / "knowledge-base"
    (kb / "raw").mkdir(parents=True)
    (kb / "wiki").mkdir(parents=True)
    (kb / "wiki" / "index.md").write_text("# Wiki Index\n\nNo pages compiled yet.\n")
    (kb / "wiki" / "log.md").write_text("# Compile Log\n\nNo compile runs yet.\n")
    return kb


@pytest.fixture
def client(kb_dir: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """TestClient wired to a fresh temp KB dir and a clean DB per test."""
    from kb.config import Settings
    import kb.config as config_mod
    import kb.db as db_mod

    monkeypatch.setattr(config_mod, "settings", Settings(
        knowledge_base_dir=kb_dir,
        gemini_api_key="",
        gemini_model="gemini-2.5-flash",
    ))
    # Reset the singleton connection so the next DB call opens against kb_dir.
    monkeypatch.setattr(db_mod, "_conn", None)
    monkeypatch.setattr(db_mod, "_conn_path", None)

    from kb.main import app
    with TestClient(app) as c:
        yield c
