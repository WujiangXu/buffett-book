"""Phase 1: Chapter plan generation. Phase 2: Chapter content generation."""

import json
import logging
import re

from .llm_utils import llm_call

from .checkpoint import is_done, mark_done, save_checkpoint
from .config import (
    MODEL, MAX_TOKENS, TEMPERATURE,
    NUM_CHAPTERS, CHAPTER_PLAN_PATH, CHAPTERS_DIR, OUTPUT_DIR,
)
from .prompts import (
    CHAPTER_PLAN_SYSTEM, CHAPTER_PLAN_USER,
    CHAPTER_SYSTEM_EN, CHAPTER_USER_EN,
    TRANSLATE_SYSTEM_ZH, TRANSLATE_USER_ZH,
    GLOSSARY_TABLE,
)

log = logging.getLogger(__name__)


def _repair_json(s: str) -> str:
    """Best-effort repair of common LLM JSON issues."""
    # Remove trailing commas before } or ]
    s = re.sub(r",\s*([}\]])", r"\1", s)
    # Fix missing commas between } { or ] [ or "value" "key"
    s = re.sub(r'([\}\]"])\s*\n\s*([{\["])', r"\1,\n\2", s)
    # Close unclosed braces/brackets (truncated output)
    opens = s.count("{") - s.count("}")
    s += "}" * max(0, opens)
    opens = s.count("[") - s.count("]")
    s += "]" * max(0, opens)
    return s


def _extract_json(text: str) -> dict:
    """Parse JSON from LLM response, with repair for common issues."""
    text = text.strip()
    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Strip markdown code fences (closed or unclosed)
    match = re.search(r"```(?:json)?\s*\n(.*?)(?:\n```|$)", text, re.DOTALL)
    if match:
        inner = match.group(1).strip()
        try:
            return json.loads(inner)
        except json.JSONDecodeError:
            text = inner
    # Extract first { to last }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        candidate = text[start:end + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            repaired = _repair_json(candidate)
            try:
                return json.loads(repaired)
            except json.JSONDecodeError:
                pass
    # Last resort: find { and repair truncated output
    if start != -1:
        candidate = text[start:]
        repaired = _repair_json(candidate)
        try:
            return json.loads(repaired)
        except json.JSONDecodeError:
            pass
    raise ValueError(f"Could not extract JSON from response:\n{text[:500]}")


def generate_chapter_plan(transcript: str) -> dict:
    """Phase 1: Analyze transcript and produce structured chapter plan."""
    log.info("Phase 1: Generating chapter plan ...")
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": CHAPTER_PLAN_SYSTEM},
            {"role": "user", "content": CHAPTER_PLAN_USER.format(transcript=transcript)},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    text = response.choices[0].message.content
    plan = _extract_json(text)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CHAPTER_PLAN_PATH.write_text(
        json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    log.info("Chapter plan saved to %s", CHAPTER_PLAN_PATH)
    return plan


def _build_toc(plan: dict) -> str:
    """Build table of contents string from chapter plan."""
    lines = []
    for ch in plan["chapters"]:
        num = ch["chapter_number"]
        title = ch["title"]
        title_cn = ch.get("title_cn", "")
        suffix = f" — {title_cn}" if title_cn else ""
        lines.append(f"Ch{num}: {title}{suffix}")
    return "\n".join(lines)


def _get_prev_tail(chapter_num: int) -> str:
    """Get last ~300 words of previous chapter for transition."""
    if chapter_num <= 1:
        return (
            "This is Chapter 1. Open with the scene-setting: October 15, 1998, "
            "University of Florida, MBA students, just weeks after the LTCM crisis."
        )
    prev_path = CHAPTERS_DIR / f"ch{chapter_num - 1:02d}_en.md"
    if not prev_path.exists():
        return "(Previous chapter not available)"
    text = prev_path.read_text(encoding="utf-8")
    words = text.split()
    tail = " ".join(words[-300:]) if len(words) > 300 else text
    return tail


def generate_chapter_en(
    plan: dict, chapter_num: int, transcript: str
) -> str:
    """Generate one English chapter with Chinese annotations."""
    ch = plan["chapters"][chapter_num - 1]
    toc = _build_toc(plan)
    prev_tail = _get_prev_tail(chapter_num)

    quotes_text = "\n".join(
        f'> "{q["quote"]}"\n  Context: {q["context"]}'
        for q in ch.get("original_quotes", [])
    )

    log.info("Generating Chapter %d (EN): %s ...", chapter_num, ch["title"])
    response = llm_call(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": CHAPTER_SYSTEM_EN.format(glossary=GLOSSARY_TABLE),
            },
            {
                "role": "user",
                "content": CHAPTER_USER_EN.format(
                    chapter_number=chapter_num,
                    chapter_title=ch["title"],
                    chapter_plan_json=json.dumps(ch, indent=2, ensure_ascii=False),
                    key_quotes=quotes_text or "(see transcript)",
                    prev_chapter_tail=prev_tail,
                    table_of_contents=toc,
                    transcript=transcript,
                ),
            },
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    text = response.choices[0].message.content
    return text


def translate_chapter_zh(en_content: str) -> str:
    """Translate an English chapter to Chinese."""
    log.info("Translating chapter to Chinese ...")
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": TRANSLATE_SYSTEM_ZH},
            {"role": "user", "content": TRANSLATE_USER_ZH.format(chapter_content=en_content)},
        ],
        temperature=0.3,
        max_tokens=MAX_TOKENS,
    )
    return response.choices[0].message.content


def generate_all_chapters(plan: dict, transcript: str, state: dict) -> dict:
    """Generate all chapters (EN + ZH) with checkpoint support."""
    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)

    for ch_num in range(1, NUM_CHAPTERS + 1):
        # English chapter
        en_key = f"ch{ch_num:02d}_en"
        en_path = CHAPTERS_DIR / f"{en_key}.md"
        if not is_done(state, en_key):
            en_text = generate_chapter_en(plan, ch_num, transcript)
            en_path.write_text(en_text, encoding="utf-8")
            log.info("Saved %s (%d chars)", en_path.name, len(en_text))
            state = mark_done(state, en_key)
            save_checkpoint(state)
        else:
            log.info("Skipping %s (already done)", en_key)
            en_text = en_path.read_text(encoding="utf-8")

        # Chinese translation
        zh_key = f"ch{ch_num:02d}_zh"
        zh_path = CHAPTERS_DIR / f"{zh_key}.md"
        if not is_done(state, zh_key):
            zh_text = translate_chapter_zh(en_text)
            zh_path.write_text(zh_text, encoding="utf-8")
            log.info("Saved %s (%d chars)", zh_path.name, len(zh_text))
            state = mark_done(state, zh_key)
            save_checkpoint(state)
        else:
            log.info("Skipping %s (already done)", zh_key)

    return state
