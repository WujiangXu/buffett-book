"""Phase 0: Download PDF and extract text via LlamaParse."""

import logging
import os

import requests

from .config import PDF_URL, PDF_PATH, EXTRACTED_TEXT_PATH, INPUT_DIR, OUTPUT_DIR

log = logging.getLogger(__name__)


def download_pdf() -> None:
    """Download the Buffett lecture PDF if not already present."""
    if PDF_PATH.exists():
        log.info("PDF already downloaded: %s", PDF_PATH)
        return
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    log.info("Downloading PDF from %s ...", PDF_URL)
    resp = requests.get(PDF_URL, timeout=60)
    resp.raise_for_status()
    PDF_PATH.write_bytes(resp.content)
    log.info("Saved PDF (%d bytes) to %s", len(resp.content), PDF_PATH)


def extract_text() -> str:
    """Extract text from PDF using LlamaParse and save to output."""
    if EXTRACTED_TEXT_PATH.exists():
        log.info("Extracted text already exists, loading from cache")
        return EXTRACTED_TEXT_PATH.read_text(encoding="utf-8")

    api_key = os.environ.get("LLAMA_CLOUD_API_KEY", "")
    if not api_key:
        raise RuntimeError(
            "LLAMA_CLOUD_API_KEY environment variable not set. "
            "Set it before running the pipeline."
        )

    from llama_parse import LlamaParse

    parser = LlamaParse(api_key=api_key, result_type="markdown")
    log.info("Parsing PDF with LlamaParse ...")
    documents = parser.load_data(str(PDF_PATH))
    text = "\n\n".join(doc.text for doc in documents)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    EXTRACTED_TEXT_PATH.write_text(text, encoding="utf-8")
    log.info("Extracted %d characters, saved to %s", len(text), EXTRACTED_TEXT_PATH)
    return text


def run_phase0() -> str:
    """Download PDF and extract text. Returns transcript text."""
    download_pdf()
    return extract_text()
