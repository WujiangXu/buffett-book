"""Configuration constants for Buffett Book pipeline."""

from pathlib import Path

# LLM
MODEL = "bedrock/us.anthropic.claude-opus-4-6-v1"
MAX_TOKENS = 16384  # Opus 4.6 supports up to 128K; llm_utils defaults to 1024
TEMPERATURE = 0.7
NUM_CHAPTERS = 8

# Paths — data lives at repo root, not inside the package
REPO_ROOT = Path(__file__).parent.parent
INPUT_DIR = REPO_ROOT / "input"
OUTPUT_DIR = REPO_ROOT / "output"
CHAPTERS_DIR = OUTPUT_DIR / "chapters"
FINAL_DIR = OUTPUT_DIR / "final"
CHECKPOINT_FILE = REPO_ROOT / "checkpoint.json"

# PDF
PDF_URL = "https://tilsonfunds.com/BuffettUofFloridaspeech.pdf"
PDF_PATH = INPUT_DIR / "buffett_florida_1998.pdf"
EXTRACTED_TEXT_PATH = OUTPUT_DIR / "extracted_text.md"
CHAPTER_PLAN_PATH = OUTPUT_DIR / "chapter_plan.json"
REVIEW_NOTES_PATH = OUTPUT_DIR / "review_notes.json"
