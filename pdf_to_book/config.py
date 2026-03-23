"""Configuration: LLM constants + book config loaded from YAML."""

from pathlib import Path

import yaml

# ── LLM constants (not book-specific) ─────────────────────────────
MODEL = "bedrock/us.anthropic.claude-opus-4-6-v1"
MAX_TOKENS = 16384
TEMPERATURE = 0.7

# ── Paths ─────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).parent.parent
INPUT_DIR = REPO_ROOT / "input"
OUTPUT_DIR = REPO_ROOT / "output"
CHAPTERS_DIR = OUTPUT_DIR / "chapters"
FINAL_DIR = OUTPUT_DIR / "final"
CHECKPOINT_FILE = REPO_ROOT / "checkpoint.json"
EXTRACTED_TEXT_PATH = OUTPUT_DIR / "extracted_text.md"
CHAPTER_PLAN_PATH = OUTPUT_DIR / "chapter_plan.json"
REVIEW_NOTES_PATH = OUTPUT_DIR / "review_notes.json"

# ── Default book config (overridden by load_book_config) ──────────
BOOK: dict = {}


def load_book_config(config_path: str | Path = "book_buffett.yaml") -> dict:
    """Load book config from YAML. Returns the config dict and sets module-level BOOK."""
    path = Path(config_path)
    if not path.is_absolute():
        path = REPO_ROOT / path
    if not path.exists():
        raise FileNotFoundError(f"Book config not found: {path}")
    # Mutate in-place so `from config import BOOK` refs stay valid
    BOOK.clear()
    BOOK.update(yaml.safe_load(path.read_text(encoding="utf-8")))

    # Derive convenience fields
    src = BOOK.get("source", {})
    bk = BOOK.get("book", {})
    BOOK["_pdf_url"] = src.get("pdf_url", "")
    BOOK["_pdf_local"] = src.get("pdf_path", "")
    BOOK["_num_chapters"] = bk.get("num_chapters", 8)
    BOOK["_slug"] = bk.get("slug", "book")
    return BOOK
