from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient


def test_get_sources_empty(client: TestClient) -> None:
    resp = client.get("/api/sources")
    assert resp.status_code == 200
    assert resp.json() == []


def test_post_creates_source(client: TestClient) -> None:
    resp = client.post("/api/sources", json={"title": "My Note", "text": "Hello world"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "My Note"
    assert data["compiled_at"] is None
    assert "id" in data
    assert "content_hash" in data
    assert "added_at" in data


def test_post_creates_files_on_disk(client: TestClient, kb_dir: Path) -> None:
    resp = client.post("/api/sources", json={"text": "Some content"})
    assert resp.status_code == 201
    source_id = resp.json()["id"]

    assert (kb_dir / "raw" / source_id / "original.md").read_text() == "Some content"
    assert (kb_dir / "raw" / source_id / "metadata.json").exists()


def test_post_missing_text_returns_422(client: TestClient) -> None:
    resp = client.post("/api/sources", json={"title": "No text here"})
    assert resp.status_code == 422


def test_get_sources_after_post(client: TestClient) -> None:
    client.post("/api/sources", json={"title": "First", "text": "Content A"})
    client.post("/api/sources", json={"title": "Second", "text": "Content B"})

    resp = client.get("/api/sources")
    assert resp.status_code == 200
    sources = resp.json()
    assert len(sources) == 2
    assert {s["title"] for s in sources} == {"First", "Second"}
