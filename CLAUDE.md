# CLAUDE.md — Project Context

## What This Is

A personal knowledge base app inspired by Andrej Karpathy's "LLM wiki" pattern.
Raw source material (notes, articles, transcripts) is compiled by an LLM into a small,
structured, interlinked markdown wiki at ingest time. Questions are answered from the
compiled wiki, not the raw sources. No RAG, no vector DB in v1.

Spec: https://docs.google.com/document/d/1c4K4xDnj45DntBtri4TOg2IG9FfVo0xv0Pa9ZIVYAE8/edit?tab=t.0

## Tech Stack

- **Backend:** FastAPI (Python), `uvicorn` for local dev
- **Frontend:** React + Vite
- **LLM:** `gemini-2.5-flash` via Google Gemini API (free tier). Model ID is in `.env` (`GEMINI_MODEL`) so it's easy to swap if Google changes the free lineup again.
- **Storage:** local filesystem (markdown + JSON, git-friendly) + SQLite catalog
- **Auth:** none — single user, local only

## Directory Layout

```
knowledge-base/
  raw/<source-id>/
    original.md       # untouched source text
    metadata.json     # { id, title, added_at, tags, content_hash }
  wiki/
    concepts/         # one file per idea/concept
    entities/         # people, tools, orgs, projects
    summaries/        # 1:1 with each raw source
    synthesis/        # cross-source analysis
    index.md          # master catalog: every page, one-line desc, grouped by type
    log.md            # append-only compile run log
  db/
    catalog.sqlite    # source and wiki page tracking
```

## Key Decisions from the Spec

- **Ingest ≠ Compile.** POST /sources writes raw content only. Compilation is a separate explicit user action.
- **Append-only updates.** When a wiki page is updated, new content is appended (with a clear marker), not rewritten. Smart diffing is v2. Preserves manual edits.
- **Contradiction flagging.** If a new source contradicts an existing wiki page, it's flagged in log.md — the existing page is left untouched.
- **Index rebuild.** wiki/index.md is fully regenerated after every compile run.
- **v1 query is naive keyword match** against index.md titles/descriptions. No embeddings.
- **LLM returns structured operations.** `{ path, action: "create" | "update", content, is_contradiction, note }`. Backend applies them.

## SQLite Schema

```sql
sources(id, title, added_at, content_hash, compiled_at)
wiki_pages(path, type, title, updated_at)
source_wiki_links(source_id, wiki_page_path)
```

## API Surface

| Method | Path | Purpose |
|--------|------|---------|
| POST | /sources | Ingest raw text |
| GET | /sources | List ingested sources |
| POST | /sources/{id}/compile | Run compilation for one source |
| GET | /wiki/index | Return index.md content (parsed) |
| GET | /wiki/pages/{path} | Return raw content of one wiki page |
| POST | /query | Ask a question |

## Frontend — Three Screens

1. **Add Source** — textarea + optional title → POST /sources → shows Compile button → POST /sources/{id}/compile → displays diff (created/updated/flagged)
2. **Browse Wiki** — list/tree from GET /wiki/index; click to rendered markdown view
3. **Ask** — question input → POST /query → answer + cited wiki pages (linked back to Browse)

## Out of Scope (v1)

- File upload / URL scraping (text paste only)
- Embeddings / vector search
- Background watchers or auto-compilation
- Multi-user / auth
- Smart wiki page diffing (append-only for now)
- Editing wiki pages from the UI

## PR Sequence

See `PR-plan.md`. PRs are in strict dependency order:
1. Repo scaffold + data model + storage layer
2. FastAPI backend — ingest & source management
3. LLM compile pipeline
4. FastAPI backend — query endpoint
5. React frontend scaffold + Add Source screen
6. Browse Wiki screen
7. Ask screen + end-to-end wiring

## Style

See `style-guide.md`.
