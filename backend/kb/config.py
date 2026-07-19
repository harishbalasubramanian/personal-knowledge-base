from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Project root is two levels up from this file (backend/kb/config.py → root).
_PROJECT_ROOT = Path(__file__).parent.parent.parent


@dataclass(frozen=True)
class Settings:
    knowledge_base_dir: Path
    gemini_api_key: str
    gemini_model: str


def _load() -> Settings:
    # KB_DIR in .env can be absolute or relative-to-project-root.
    # If not set, default to <project-root>/knowledge-base.
    kb_env = os.getenv("KB_DIR")
    kb_dir = Path(kb_env) if kb_env else _PROJECT_ROOT / "knowledge-base"
    return Settings(
        knowledge_base_dir=kb_dir,
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    )


# Single instance — the rest of the codebase imports this, never reads env directly.
settings = _load()
