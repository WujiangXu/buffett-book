"""Configuration constants for Buffett Book pipeline."""

from pathlib import Path

# LLM
MODEL = "bedrock/us.anthropic.claude-opus-4-6-v1"
# llm_call defaults to max_tokens=1024 which truncates output.
# Opus 4.6 supports up to 128K output tokens on Bedrock.
MAX_TOKENS = 16384
TEMPERATURE = 0.7
NUM_CHAPTERS = 8

# Paths
BASE_DIR = Path(__file__).parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
CHAPTERS_DIR = OUTPUT_DIR / "chapters"
FINAL_DIR = OUTPUT_DIR / "final"
CHECKPOINT_FILE = BASE_DIR / "checkpoint.json"

# PDF
PDF_URL = "https://tilsonfunds.com/BuffettUofFloridaspeech.pdf"
PDF_PATH = INPUT_DIR / "buffett_florida_1998.pdf"
EXTRACTED_TEXT_PATH = OUTPUT_DIR / "extracted_text.md"
CHAPTER_PLAN_PATH = OUTPUT_DIR / "chapter_plan.json"
REVIEW_NOTES_PATH = OUTPUT_DIR / "review_notes.json"

# EC2
EC2_BASE_URL = "http://ec2-35-81-151-43.us-west-2.compute.amazonaws.com:30000"
LOCAL_VENV = "/common/users/wx139/env/buffett_book"
EC2_VENV = "/home/ubuntu/env/buffett_book"
