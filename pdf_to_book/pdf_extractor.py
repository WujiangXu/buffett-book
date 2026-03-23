"""Phase 0: Download PDF and extract text via LlamaParse."""

import logging
import os
from pathlib import Path

import requests

from .config import BOOK, EXTRACTED_TEXT_PATH, INPUT_DIR, OUTPUT_DIR

log = logging.getLogger(__name__)


def download_pdf() -> Path:
    """Download or locate the source PDF. Returns path to PDF."""
    src = BOOK.get("source", {})
    # Local path takes priority
    local = src.get("pdf_path", "")
    if local:
        p = Path(local)
        if not p.is_absolute():
            from .config import REPO_ROOT
            p = REPO_ROOT / p
        if p.exists():
            log.info("Using local PDF: %s", p)
            return p
        raise FileNotFoundError(f"Local PDF not found: {p}")

    # Download from URL
    url = src.get("pdf_url", "")
    if not url:
        raise RuntimeError("No pdf_url or pdf_path in book config")

    pdf_name = url.rsplit("/", 1)[-1] or "source.pdf"
    pdf_path = INPUT_DIR / pdf_name
    if pdf_path.exists():
        log.info("PDF already downloaded: %s", pdf_path)
        return pdf_path

    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    log.info("Downloading PDF from %s ...", url)
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    pdf_path.write_bytes(resp.content)
    log.info("Saved PDF (%d bytes) to %s", len(resp.content), pdf_path)
    return pdf_path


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

    pdf_path = download_pdf()

    from llama_parse import LlamaParse

    parser = LlamaParse(api_key=api_key, result_type="markdown")
    log.info("Parsing PDF with LlamaParse ...")
    documents = parser.load_data(str(pdf_path))
    text = "\n\n".join(doc.text for doc in documents)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    EXTRACTED_TEXT_PATH.write_text(text, encoding="utf-8")
    log.info("Extracted %d characters, saved to %s", len(text), EXTRACTED_TEXT_PATH)
    return text


def run_phase0() -> str:
    """Download PDF and extract text. Returns transcript text."""
    download_pdf()
    return extract_text()
