"""Phase 3: Generate Introduction and Conclusion."""

import json
import logging

from .llm_utils import llm_call

from .config import MODEL, MAX_TOKENS, TEMPERATURE, BOOK, OUTPUT_DIR, CHAPTER_PLAN_PATH
from .prompts import (
    intro_system, intro_user_en, conclusion_user_en,
    translate_system_zh, TRANSLATE_USER_ZH,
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
    toc = _load_toc()
    log.info("Generating Introduction (EN) ...")
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": intro_system(BOOK)},
            {"role": "user", "content": intro_user_en(BOOK, toc)},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    return response.choices[0].message.content


def generate_conclusion_en() -> str:
    toc = _load_toc()
    log.info("Generating Conclusion (EN) ...")
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": intro_system(BOOK)},
            {"role": "user", "content": conclusion_user_en(BOOK, toc)},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    return response.choices[0].message.content


def _translate(en_text: str) -> str:
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": translate_system_zh(BOOK)},
            {"role": "user", "content": TRANSLATE_USER_ZH.format(chapter_content=en_text)},
        ],
        temperature=0.3,
        max_tokens=MAX_TOKENS,
    )
    return response.choices[0].message.content


def generate_bookends(state: dict) -> dict:
    from .checkpoint import is_done, mark_done, save_checkpoint

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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

    if not is_done(state, "intro_zh"):
        zh = _translate(text)
        (OUTPUT_DIR / "intro_zh.md").write_text(zh, encoding="utf-8")
        state = mark_done(state, "intro_zh")
        save_checkpoint(state)
        log.info("Saved intro_zh.md")
    else:
        log.info("Skipping intro_zh (done)")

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

    if not is_done(state, "conclusion_zh"):
        zh = _translate(text)
        (OUTPUT_DIR / "conclusion_zh.md").write_text(zh, encoding="utf-8")
        state = mark_done(state, "conclusion_zh")
        save_checkpoint(state)
        log.info("Saved conclusion_zh.md")
    else:
        log.info("Skipping conclusion_zh (done)")

    return state
