# PR Plan — Personal Knowledge Base

Sequenced build plan. Each PR is independently reviewable and mergeable without breaking the app.
Later PRs assume earlier ones are merged.

---

## PR 1 — Repo Scaffold & Data Model

**Goal:** Establish the project skeleton, directory conventions, and storage layer so every later PR has a stable foundation to build on.

**Scope:**
- `knowledge-base/` directory tree: `raw/`, `wiki/concepts/`, `wiki/entities/`, `wiki/summaries/`, `wiki/synthesis/`, `db/`
- SQLite setup: create `catalog.sqlite` with the three tables (`sources`, `wiki_pages`, `source_wiki_links`) via a migration script
- Python module structure: `backend/` with `db.py` (connection + schema init), `storage.py` (read/write helpers for raw files and wiki pages), `models.py` (Pydantic types for Source, WikiPage, PageOperation)
- Vite + React frontend scaffold: bare app with placeholder routes for the three screens
- `pyproject.toml` / `requirements.txt`, `.env.example`, `.gitignore`
- Seed a `wiki/index.md` and `wiki/log.md` as empty stubs

**Out of scope:** Any LLM calls, FastAPI routes, real UI.

**Why first:** Everything else is a filesystem or DB operation. The path conventions, Pydantic shapes, and storage helpers established here are imported by every later PR.

---

## PR 2 — FastAPI Backend: Ingest & Source Management

**Goal:** Let users ingest raw text via the API and inspect what's been ingested. No compilation yet.

**Scope:**
- FastAPI app entry point (`main.py`), CORS config for local dev
- `POST /sources` — accept `{ title?, text }`, generate a slug/uuid id, write `raw/<id>/original.md` and `metadata.json`, compute content hash, insert into `sources` table, return the created source record
- `GET /sources` — return all rows from `sources` with their metadata
- Unit tests for the two endpoints (happy path + missing body)

**Out of scope:** Compilation, wiki writes, LLM.

**Why here:** Ingest is a prerequisite for compile (PR 3). Keeping it separate makes each PR reviewable in isolation.

---

## PR 3 — LLM Compile Pipeline

**Goal:** Implement `POST /sources/{id}/compile` — the core intelligence of the app.

**Scope:**
- LLM client wrapper (thin abstraction over the chosen model's SDK; makes swapping models easy later)
- System prompt: instructs the LLM to extract concepts/entities, decide create vs update per index.md, write a summary page, flag contradictions, and return structured `PageOperation` list
- Backend applies each operation:
  - `create` → write new wiki markdown file (with YAML frontmatter), insert `wiki_pages` row, insert `source_wiki_links` rows
  - `update` → append clearly-marked new section to existing file (no rewrites), update `wiki_pages` row
  - `is_contradiction: true` → append flagged entry to `log.md`, leave existing page untouched
- Rebuild `wiki/index.md` after every compile (flat list, one-line desc per page, grouped by type)
- Append a run entry to `log.md`
- Update `compiled_at` in `sources`
- Return the list of operations performed (used by the frontend to show the diff)

**Out of scope:** Query, frontend.

**Why here:** This is the hardest and most stateful PR. Isolating it lets us iterate on the prompt and apply logic without UI noise.

---

## PR 4 — FastAPI Backend: Wiki Read & Query Endpoints

**Goal:** Expose the compiled wiki and answer questions from it.

**Scope:**
- `GET /wiki/index` — parse `wiki/index.md` and return structured page list (path, type, title, one-liner)
- `GET /wiki/pages/{path}` — return raw markdown content of a wiki page (404 if not found)
- `POST /query` — `{ question: string }`:
  1. Keyword-match question against titles/descriptions in `index.md` to select top pages (v1 naive: simple substring/token overlap)
  2. Call LLM with retrieved pages as context; ask for answer + citations
  3. Return `{ answer, sources_used: [wiki_page_paths] }`

**Out of scope:** Frontend, any embedding-based retrieval.

**Why here:** Read endpoints are needed by the Browse and Ask screens. Isolating them from the compile pipeline keeps PRs focused.

---

## PR 5 — Frontend: Scaffold & Add Source Screen

**Goal:** Wire the React app to the backend and implement the first user-facing flow: paste text → ingest → compile → see the result.

**Scope:**
- React Router setup with routes for `/`, `/wiki`, `/ask`
- API client module (`src/api.ts`) — typed wrappers around all backend endpoints
- **Add Source screen** (`/`):
  - Textarea + optional title field
  - Submit → `POST /sources` → show success + source id
  - "Compile" button → `POST /sources/{id}/compile` → display the returned page operations as a diff summary (pages created / updated / flagged as contradictions)
- Basic shared layout: nav bar with links to the three screens
- Loading and error states for both API calls

**Out of scope:** Browse and Ask screens (those come next).

**Why here:** Add Source is the entry point to the whole system. Getting it end-to-end first validates the full backend pipeline before building the read-side UI.

---

## PR 6 — Frontend: Browse Wiki Screen

**Goal:** Let users explore the compiled wiki from the browser.

**Scope:**
- **Browse screen** (`/wiki`):
  - Fetch `GET /wiki/index` and render a grouped list (concepts / entities / summaries / synthesis)
  - Click a page → fetch `GET /wiki/pages/{path}` and render its markdown (`react-markdown`)
  - Back button / breadcrumb to return to the index list
- Handle empty state (no pages compiled yet)

**Out of scope:** Editing wiki pages from the UI (out of scope per spec).

**Why here:** Browse depends on PR 4's read endpoints and PR 5's shared layout/API client.

---

## PR 7 — Frontend: Ask Screen & End-to-End Polish

**Goal:** Complete the app with the Ask screen, and do a final pass of polish across all three screens.

**Scope:**
- **Ask screen** (`/ask`):
  - Single question input → `POST /query` → display answer + cited wiki pages as links into the Browse view
  - Empty/error states
- **Polish pass:**
  - Consistent loading spinners and error messages across all screens
  - Links from the Ask answer to the Browse wiki page view
  - README with setup instructions (`uvicorn`, `npm run dev`, env vars)

**Why last:** Ask depends on the query endpoint (PR 4) and the Browse view (PR 6) for its citation links. It's also the lightest PR — makes a clean final deliverable.

---

## Summary Table

| PR | Title | Key Deliverable |
|----|-------|-----------------|
| 1 | Repo Scaffold & Data Model | Filesystem layout, SQLite schema, Pydantic models, Vite scaffold |
| 2 | Backend: Ingest & Source Management | `POST /sources`, `GET /sources`, raw file writes |
| 3 | LLM Compile Pipeline | `POST /sources/{id}/compile`, wiki page ops, index rebuild, log |
| 4 | Backend: Wiki Read & Query | `GET /wiki/index`, `GET /wiki/pages/{path}`, `POST /query` |
| 5 | Frontend: Add Source Screen | End-to-end ingest + compile flow in the UI |
| 6 | Frontend: Browse Wiki Screen | Index list + rendered wiki page view |
| 7 | Frontend: Ask Screen & Polish | Question → answer + citations; README; final polish |
