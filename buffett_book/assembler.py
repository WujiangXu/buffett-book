"""Assemble final book Markdown from generated parts."""

import logging

from .config import NUM_CHAPTERS, OUTPUT_DIR, CHAPTERS_DIR, FINAL_DIR

log = logging.getLogger(__name__)

BOOK_TITLE_EN = "Lessons from Omaha: What Warren Buffett Taught MBA Students in 1998"
BOOK_TITLE_ZH = "奥马哈的智慧：巴菲特1998年佛罗里达大学演讲精解"
BOOK_SUBTITLE_EN = "从奥马哈到华尔街"


def assemble_book(lang: str) -> str:
    """Assemble all parts into a single Markdown book.

    Args:
        lang: "en" or "zh"

    Returns:
        Full book text.
    """
    suffix = lang  # en or zh
    parts = []

    # Title page
    if lang == "en":
        parts.append(f"# {BOOK_TITLE_EN}\n\n*{BOOK_SUBTITLE_EN}*\n")
    else:
        parts.append(f"# {BOOK_TITLE_ZH}\n")

    parts.append("---\n")

    # Table of contents
    parts.append("## Table of Contents\n" if lang == "en" else "## 目录\n")
    for i in range(1, NUM_CHAPTERS + 1):
        ch_path = CHAPTERS_DIR / f"ch{i:02d}_{suffix}.md"
        if ch_path.exists():
            # Extract first heading as chapter title
            first_line = ch_path.read_text(encoding="utf-8").split("\n")[0]
            title = first_line.lstrip("#").strip() if first_line.startswith("#") else f"Chapter {i}"
            parts.append(f"- [{title}](#chapter-{i})\n")

    parts.append("\n---\n")

    # Introduction
    intro_path = OUTPUT_DIR / f"intro_{suffix}.md"
    if intro_path.exists():
        parts.append(intro_path.read_text(encoding="utf-8"))
        parts.append("\n\n---\n")

    # Chapters
    for i in range(1, NUM_CHAPTERS + 1):
        ch_path = CHAPTERS_DIR / f"ch{i:02d}_{suffix}.md"
        if ch_path.exists():
            parts.append(ch_path.read_text(encoding="utf-8"))
            parts.append("\n\n---\n")
        else:
            log.warning("Missing chapter file: %s", ch_path)

    # Conclusion
    concl_path = OUTPUT_DIR / f"conclusion_{suffix}.md"
    if concl_path.exists():
        parts.append(concl_path.read_text(encoding="utf-8"))

    # Assemble
    book = "\n".join(parts)

    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    out_path = FINAL_DIR / f"buffett_book_{suffix}.md"
    out_path.write_text(book, encoding="utf-8")

    word_count = len(book.split())
    log.info("Assembled %s book: %d words → %s", lang.upper(), word_count, out_path)
    return book
