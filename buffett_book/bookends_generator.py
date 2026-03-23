"""Phase 3: Generate Introduction and Conclusion."""

import json
import logging

from .llm_utils import llm_call

from .config import MODEL, MAX_TOKENS, TEMPERATURE, OUTPUT_DIR, CHAPTER_PLAN_PATH
from .prompts import (
    INTRO_SYSTEM, INTRO_USER_EN,
    CONCLUSION_USER_EN,
    TRANSLATE_SYSTEM_ZH, TRANSLATE_USER_ZH,
    GLOSSARY_TABLE, CHAPTER_SYSTEM_EN,
)

log = logging.getLogger(__name__)


def _load_toc() -> str:
    plan = json.loads(CHAPTER_PLAN_PATH.read_text(encoding="utf-8"))
    lines = []
    for ch in plan["chapters"]:
        num = ch["chapter_number"]
        title = ch["title"]
        title_cn = ch.get("title_cn", "")
        suffix = f" — {title_cn}" if title_cn else ""
        lines.append(f"Ch{num}: {title}{suffix}")
    return "\n".join(lines)


def generate_introduction_en() -> str:
    """Generate English introduction."""
    toc = _load_toc()
    log.info("Generating Introduction (EN) ...")
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": INTRO_SYSTEM},
            {"role": "user", "content": INTRO_USER_EN.format(table_of_contents=toc)},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    return response.choices[0].message.content


def generate_conclusion_en() -> str:
    """Generate English conclusion."""
    toc = _load_toc()
    log.info("Generating Conclusion (EN) ...")
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": INTRO_SYSTEM},
            {"role": "user", "content": CONCLUSION_USER_EN.format(table_of_contents=toc)},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    return response.choices[0].message.content


def _translate(en_text: str) -> str:
    """Translate to Chinese."""
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": TRANSLATE_SYSTEM_ZH},
            {"role": "user", "content": TRANSLATE_USER_ZH.format(chapter_content=en_text)},
        ],
        temperature=0.3,
        max_tokens=MAX_TOKENS,
    )
    return response.choices[0].message.content


def generate_bookends(state: dict) -> dict:
    """Generate intro + conclusion in both languages."""
    from .checkpoint import is_done, mark_done, save_checkpoint

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Introduction EN
    intro_en_path = OUTPUT_DIR / "intro_en.md"
    if not is_done(state, "intro_en"):
        text = generate_introduction_en()
        intro_en_path.write_text(text, encoding="utf-8")
        state = mark_done(state, "intro_en")
        save_checkpoint(state)
        log.info("Saved intro_en.md")
    else:
        text = intro_en_path.read_text(encoding="utf-8")
        log.info("Skipping intro_en (done)")

    # Introduction ZH
    if not is_done(state, "intro_zh"):
        zh = _translate(text)
        (OUTPUT_DIR / "intro_zh.md").write_text(zh, encoding="utf-8")
        state = mark_done(state, "intro_zh")
        save_checkpoint(state)
        log.info("Saved intro_zh.md")
    else:
        log.info("Skipping intro_zh (done)")

    # Conclusion EN
    concl_en_path = OUTPUT_DIR / "conclusion_en.md"
    if not is_done(state, "conclusion_en"):
        text = generate_conclusion_en()
        concl_en_path.write_text(text, encoding="utf-8")
        state = mark_done(state, "conclusion_en")
        save_checkpoint(state)
        log.info("Saved conclusion_en.md")
    else:
        text = concl_en_path.read_text(encoding="utf-8")
        log.info("Skipping conclusion_en (done)")

    # Conclusion ZH
    if not is_done(state, "conclusion_zh"):
        zh = _translate(text)
        (OUTPUT_DIR / "conclusion_zh.md").write_text(zh, encoding="utf-8")
        state = mark_done(state, "conclusion_zh")
        save_checkpoint(state)
        log.info("Saved conclusion_zh.md")
    else:
        log.info("Skipping conclusion_zh (done)")

    return state
