"""Assemble final book Markdown from generated parts."""

import logging

from .config import BOOK, OUTPUT_DIR, CHAPTERS_DIR, FINAL_DIR

log = logging.getLogger(__name__)


def assemble_book(lang: str) -> str:
    """Assemble all parts into a single Markdown book."""
    bk = BOOK.get("book", {})
    num_chapters = BOOK.get("_num_chapters", 8)
    slug = BOOK.get("_slug", "book")
    suffix = lang
    parts = []

    # Title page
    if lang == "en":
        title = bk.get("title_en", "Untitled")
        subtitle = bk.get("subtitle_en", "")
        parts.append(f"# {title}\n")
        if subtitle:
            parts.append(f"*{subtitle}*\n")
    else:
        title = bk.get("title_zh", bk.get("title_en", "无题"))
        parts.append(f"# {title}\n")

    parts.append("---\n")

    # Table of contents
    parts.append("## Table of Contents\n" if lang == "en" else "## 目录\n")
    for i in range(1, num_chapters + 1):
        ch_path = CHAPTERS_DIR / f"ch{i:02d}_{suffix}.md"
        if ch_path.exists():
            first_line = ch_path.read_text(encoding="utf-8").split("\n")[0]
            ch_title = first_line.lstrip("#").strip() if first_line.startswith("#") else f"Chapter {i}"
            parts.append(f"- [{ch_title}](#chapter-{i})\n")

    parts.append("\n---\n")

    # Introduction
    intro_path = OUTPUT_DIR / f"intro_{suffix}.md"
    if intro_path.exists():
        parts.append(intro_path.read_text(encoding="utf-8"))
        parts.append("\n\n---\n")

    # Chapters
    for i in range(1, num_chapters + 1):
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

    book = "\n".join(parts)

    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    out_path = FINAL_DIR / f"{slug}_{suffix}.md"
    out_path.write_text(book, encoding="utf-8")

    word_count = len(book.split())
    log.info("Assembled %s book: %d words → %s", lang.upper(), word_count, out_path)
    return book
