# personal-knowledge-base

A personal knowledge base app inspired by Andrej Karpathy's "LLM wiki" pattern.
Raw source text is compiled by an LLM into a structured, interlinked markdown wiki.
Questions are answered from the compiled wiki, not the raw sources.

## Setup

### 1. Clone & env

```bash
cp .env.example .env
# Fill in GEMINI_API_KEY in .env
```

### 2. Backend

```bash
cd backend
uv sync             # installs deps into .venv
uv run uvicorn kb.main:app --reload
# API runs at http://localhost:8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# UI runs at http://localhost:5173
```

## Project layout

```
backend/      Python/FastAPI backend (kb package)
frontend/     React/Vite frontend
knowledge-base/
  raw/        Untouched source dumps (committed)
  wiki/       LLM-compiled markdown wiki (committed)
  db/         SQLite catalog (gitignored — reconstructible)
```

See `CLAUDE.md` for architecture decisions and `PR-plan.md` for the build sequence.
