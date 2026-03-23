#!/usr/bin/env python3
"""PDF-to-Book Generation Pipeline.

Transforms any PDF (lecture, paper, interview) into an educational
bilingual book (English + Chinese) via multi-phase LLM calls.

Usage:
    python -m buffett_book --config book_buffett.yaml
    python -m buffett_book --config book_buffett.yaml --from-phase chapters
    python -m buffett_book --config book_buffett.yaml --reset

Environment variables:
    LLAMA_CLOUD_API_KEY  — Required for PDF extraction (Phase 0)
    AWS credentials      — Required for Bedrock Opus (Phases 1-4)
"""

import argparse
import json
import logging
import sys

from .checkpoint import load_checkpoint, save_checkpoint, is_done, mark_done
from .config import (
    load_book_config, BOOK,
    CHAPTER_PLAN_PATH, EXTRACTED_TEXT_PATH, CHECKPOINT_FILE,
    OUTPUT_DIR, CHAPTERS_DIR, FINAL_DIR,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("buffett_book")

PHASES = ["pdf", "plan", "chapters", "bookends", "review", "assemble"]


def run_pipeline(from_phase: str | None = None, reset: bool = False):
    if reset and CHECKPOINT_FILE.exists():
        CHECKPOINT_FILE.unlink()
        log.info("Checkpoint reset.")

    state = load_checkpoint()

    start_idx = 0
    if from_phase:
        if from_phase not in PHASES:
            log.error("Unknown phase: %s. Valid: %s", from_phase, PHASES)
            sys.exit(1)
        start_idx = PHASES.index(from_phase)
        log.info("Starting from phase: %s", from_phase)

    for d in [OUTPUT_DIR, CHAPTERS_DIR, FINAL_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    # ── Phase 0: PDF extraction ──────────────────────────────────
    if start_idx <= 0 and not is_done(state, "pdf"):
        log.info("=" * 60)
        log.info("Phase 0: PDF Extraction")
        log.info("=" * 60)
        from .pdf_extractor import run_phase0
        transcript = run_phase0()
        state = mark_done(state, "pdf")
        save_checkpoint(state)
    else:
        if EXTRACTED_TEXT_PATH.exists():
            transcript = EXTRACTED_TEXT_PATH.read_text(encoding="utf-8")
            log.info("Loaded extracted text (%d chars)", len(transcript))
        else:
            log.error("No extracted text found. Run with --from-phase pdf first.")
            sys.exit(1)

    # ── Phase 1: Chapter plan ────────────────────────────────────
    if start_idx <= 1 and not is_done(state, "plan"):
        log.info("=" * 60)
        log.info("Phase 1: Chapter Plan Generation")
        log.info("=" * 60)
        from .chapter_generator import generate_chapter_plan
        plan = generate_chapter_plan(transcript)
        state = mark_done(state, "plan")
        save_checkpoint(state)
    else:
        if CHAPTER_PLAN_PATH.exists():
            plan = json.loads(CHAPTER_PLAN_PATH.read_text(encoding="utf-8"))
            log.info("Loaded chapter plan (%d chapters)", len(plan.get("chapters", [])))
        else:
            log.error("No chapter plan found. Run with --from-phase plan first.")
            sys.exit(1)

    # ── Phase 2: Generate chapters ───────────────────────────────
    if start_idx <= 2:
        log.info("=" * 60)
        log.info("Phase 2: Chapter Generation (EN + ZH)")
        log.info("=" * 60)
        from .chapter_generator import generate_all_chapters
        state = generate_all_chapters(plan, transcript, state)

    # ── Phase 3: Introduction + Conclusion ───────────────────────
    if start_idx <= 3:
        log.info("=" * 60)
        log.info("Phase 3: Introduction + Conclusion")
        log.info("=" * 60)
        from .bookends_generator import generate_bookends
        state = generate_bookends(state)

    # ── Phase 4: Quality review ──────────────────────────────────
    if start_idx <= 4 and not is_done(state, "review"):
        log.info("=" * 60)
        log.info("Phase 4: Quality Review")
        log.info("=" * 60)
        from .assembler import assemble_book
        en_manuscript = assemble_book("en")
        from .quality_reviewer import review_manuscript
        review = review_manuscript(en_manuscript)
        state = mark_done(state, "review")
        save_checkpoint(state)
        log.info("Review complete. Score: %s/10", review.get("overall_score", "?"))
    else:
        log.info("Skipping review (done)")

    # ── Phase 5: Final assembly ──────────────────────────────────
    if start_idx <= 5:
        log.info("=" * 60)
        log.info("Phase 5: Final Assembly")
        log.info("=" * 60)
        from .assembler import assemble_book
        en_book = assemble_book("en")
        zh_book = assemble_book("zh")
        log.info("English book: ~%d words", len(en_book.split()))
        log.info("Chinese book: ~%d characters", len(zh_book))
        state = mark_done(state, "assemble")
        save_checkpoint(state)

    slug = BOOK.get("_slug", "book")
    log.info("=" * 60)
    log.info("Pipeline complete!")
    log.info("  EN: %s", FINAL_DIR / f"{slug}_en.md")
    log.info("  ZH: %s", FINAL_DIR / f"{slug}_zh.md")
    log.info("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="PDF-to-Book Generation Pipeline")
    parser.add_argument(
        "--config", default="book_buffett.yaml",
        help="Path to book YAML config (default: book_buffett.yaml)",
    )
    parser.add_argument(
        "--from-phase", choices=PHASES,
        help="Start from a specific phase (skip earlier phases)",
    )
    parser.add_argument(
        "--reset", action="store_true",
        help="Delete checkpoint and start fresh",
    )
    parser.add_argument(
        "--model", default=None,
        help="Override LLM model (e.g. gpt-4o-mini for testing)",
    )
    args = parser.parse_args()

    # Load book config before running pipeline
    load_book_config(args.config)
    if args.model:
        import buffett_book.config as _cfg
        _cfg.MODEL = args.model
        log.info("Model override: %s", args.model)
    log.info("Loaded config: %s", args.config)
    log.info("Book: %s", BOOK.get("book", {}).get("title_en", "Untitled"))

    run_pipeline(from_phase=args.from_phase, reset=args.reset)


if __name__ == "__main__":
    main()
