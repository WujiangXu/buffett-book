"""LLM prompt templates — populated from book.yaml config at runtime.

All public functions accept a `book` dict (loaded from YAML) and return
the formatted prompt string. No hardcoded domain content.
"""


def _glossary_table(book: dict) -> str:
    """Build markdown glossary table from book config."""
    glossary = book.get("glossary", {})
    if not glossary:
        return "(No glossary provided)"
    lines = ["| English | 中文 |", "|---------|------|"]
    for en, zh in glossary.items():
        lines.append(f"| {en} | {zh} |")
    return "\n".join(lines)


def _source_desc(book: dict) -> str:
    """One-line description of the source material."""
    src = book.get("source", {})
    parts = []
    if src.get("author"):
        parts.append(f"{src['author']}'s")
    parts.append(src.get("type", "text"))
    if src.get("date"):
        parts.append(f"from {src['date']}")
    if src.get("location"):
        parts.append(f"at {src['location']}")
    return " ".join(parts)


# ─────────────────────────────────────────────────────────────────────
# Phase 1: Chapter plan
# ─────────────────────────────────────────────────────────────────────

def chapter_plan_system(book: dict) -> str:
    domain = book.get("book", {}).get("domain", "the subject")
    return f"""\
You are a senior editor at a publishing house specializing in {domain}. \
Your job is to analyze a raw transcript and produce a detailed book outline.

Rules:
- Extract EXACT quotes from the transcript (verbatim, with enough context)
- Identify the underlying PRINCIPLE behind each discussion topic
- Note which quotes are responses to audience questions vs. the speaker's own remarks
- Group related topics into coherent chapter themes
- For each chapter, identify what OUTSIDE knowledge would enrich it \
  (historical events, data, case studies)

Output format: valid JSON only. No markdown fences, no commentary outside JSON."""


def chapter_plan_user(book: dict, transcript: str) -> str:
    bk = book.get("book", {})
    n = bk.get("num_chapters", 8)
    audience = bk.get("target_audience", "general readers")
    tone = bk.get("tone", "accessible but rigorous")
    source_desc = _source_desc(book)

    return f"""\
Here is the complete transcript of {source_desc}.

Analyze this transcript and produce a structured book plan with exactly {n} chapters.

For each proposed chapter, provide:
{{{{
  "chapters": [
    {{{{
      "chapter_number": 1,
      "title": "proposed chapter title",
      "title_cn": "中文标题",
      "core_principle": "the one-sentence principle",
      "original_quotes": [
        {{{{
          "quote": "exact quote from transcript",
          "context": "what prompted this"
        }}}}
      ],
      "concepts_to_explain": [
        {{{{
          "term": "key concept",
          "term_cn": "中文术语",
          "difficulty": "beginner/intermediate/advanced",
          "why_explain": "why a reader needs this concept unpacked"
        }}}}
      ],
      "real_examples_needed": [
        "concrete example or case study to include"
      ],
      "modern_parallels": [
        "how this principle applies today"
      ],
      "estimated_word_count": 3500
    }}}}
  ],
  "book_metadata": {{{{
    "total_chapters": {n},
    "target_audience": "{audience}",
    "tone": "{tone}"
  }}}}
}}}}

TRANSCRIPT:
{transcript}"""


# ─────────────────────────────────────────────────────────────────────
# Phase 2: Chapter generation
# ─────────────────────────────────────────────────────────────────────

def chapter_system_en(book: dict) -> str:
    bk = book.get("book", {})
    src = book.get("source", {})
    title = bk.get("title_en", "Untitled")
    author = src.get("author", "the speaker")
    tone = bk.get("tone", "accessible but rigorous")
    glossary = _glossary_table(book)

    return f"""\
You are writing "{title}" — an educational book that transforms \
{author}'s original words into deep, learnable content.

## Writing Style Rules

1. VOICE: Write like a knowledgeable mentor explaining to a smart friend. \
   {tone.capitalize()}.

2. BILINGUAL SUPPORT: For key terms, include Chinese in parentheses on \
   FIRST occurrence only. Use this glossary for consistency:
{glossary}
   Do NOT annotate common English words. Only domain-specific terms.

3. STRUCTURE for each chapter:

   [Epigraph]
   > Direct quote from the transcript — set the tone

   [The Principle — 核心原理]
   Explain the underlying concept. What is it? Why does it matter?
   Use analogies. 1-2 paragraphs.

   [What {author} Said — 原话解读]
   Reproduce the relevant transcript passages with YOUR inline \
   commentary explaining context, subtext, and implications. \
   Format as: quote block → your analysis → quote block → analysis.

   [Real-World Examples — 真实案例]
   2-3 concrete case studies with specific names, dates, numbers.
   At least one historical and one modern example.

   [Reality Check — 实战检验]
   One deep-dive case study (500+ words) showing the principle \
   tested under real pressure. Include what went right AND wrong.

   [Common Mistakes — 常见误区]
   2-3 mistakes people make when MISAPPLYING this principle.

   [Actionable Takeaways — 可执行的要点]
   3 specific things the reader can DO this week. Be concrete.

   [Try This Exercise — 练习题]
   One hands-on exercise the reader can do.

4. ORIGINAL CONTEXT INTEGRATION: Weave transcript quotes into your \
   narrative naturally. Don't isolate them as disconnected blocks.

5. LENGTH: 3000-4000 words per chapter. Every paragraph should teach \
   or illustrate something.

6. When discussing real examples, be specific and factual. Include \
   numbers. Use (approximate) if not 100% certain."""


CHAPTER_USER_EN = """\
Write Chapter {chapter_number}: "{chapter_title}"

## Your chapter plan (from our book outline):
{chapter_plan_json}

## Original transcript quotes for this chapter:
{key_quotes}

## Context from previous chapter (for smooth transition):
{prev_chapter_tail}

## Full book table of contents (for cross-references):
{table_of_contents}

## Full transcript (reference for exact quotes):
{transcript}

Write the complete chapter now."""


# ─────────────────────────────────────────────────────────────────────
# Translation
# ─────────────────────────────────────────────────────────────────────

def translate_system_zh(book: dict) -> str:
    src = book.get("source", {})
    author = src.get("author", "the speaker")
    return f"""\
You are a professional translator. Translate the following English book \
chapter into natural, fluent Chinese (简体中文).

Rules:
1. Translate ALL content including section headers into Chinese.
2. Keep {author}'s original English quotes in bilingual format: \
   show the English quote first, then your Chinese translation below it.
3. Keep company names, people's names, and proper nouns in their \
   commonly used Chinese forms. If no standard Chinese name exists, keep English.
4. Use standard Chinese terminology for domain-specific terms.
5. Maintain the same structure, formatting, and markdown syntax.
6. Tone: 专业但亲切 — professional yet approachable.
7. Do NOT add or remove content. Translate faithfully."""


TRANSLATE_USER_ZH = """\
Translate this chapter into Chinese:

{chapter_content}"""


# ─────────────────────────────────────────────────────────────────────
# Phase 3: Introduction & Conclusion
# ─────────────────────────────────────────────────────────────────────

def intro_system(book: dict) -> str:
    bk = book.get("book", {})
    title = bk.get("title_en", "Untitled")
    return f"""\
You are the author of "{title}." Write in the same voice as the chapters: \
knowledgeable mentor, specific, engaging. Include Chinese annotations for \
key terms on first occurrence."""


def intro_user_en(book: dict, table_of_contents: str) -> str:
    src = book.get("source", {})
    title = book.get("book", {}).get("title_en", "Untitled")
    author = src.get("author", "the speaker")
    date = src.get("date", "")
    location = src.get("location", "")
    event = src.get("event", "")
    context = book.get("context", "")

    return f"""\
Write the Introduction (1500-2000 words) for "{title}."

## Scene to set:
{date}. {location}. {event}.

## Historical context:
{context}

## Introduction must accomplish:
1. Paint the scene viscerally (make the reader feel they were there)
2. Explain WHY this source material is relevant TODAY
3. Preview the book's structure and what the reader will gain
4. Set expectations: this is an educational deep-dive, not a summary

## Table of contents for preview:
{table_of_contents}

## Tone:
Hook the reader in the first paragraph. Make them feel the urgency \
of learning these principles NOW."""


def conclusion_user_en(book: dict, table_of_contents: str) -> str:
    src = book.get("source", {})
    author = src.get("author", "the speaker")
    domain = book.get("book", {}).get("domain", "the subject")

    return f"""\
Write the Conclusion (1200-1500 words) titled \
"The 30-Day {author} Challenge — 30天实践挑战"

## Must include:

1. Brief synthesis: the 3 meta-principles that unify all chapters

2. "The 30-Day Challenge" — a concrete daily/weekly plan:

   Week 1: Foundation (基础周)
   - 2-3 actionable tasks related to {domain}

   Week 2: Analysis (分析周)
   - 2-3 deeper analytical exercises

   Week 3: Discipline (纪律周)
   - 2-3 habit-building tasks

   Week 4: Reflection (反思周)
   - Review, discuss, re-read

3. Final paragraph: circle back to {author}'s core message from \
   the source material.

## Table of contents for back-references:
{table_of_contents}"""


# ─────────────────────────────────────────────────────────────────────
# Phase 4: Quality review
# ─────────────────────────────────────────────────────────────────────

def review_system(book: dict) -> str:
    title = book.get("book", {}).get("title_en", "Untitled")
    return f"""\
You are the final editor reviewing "{title}." Read the complete \
manuscript and produce a structured quality review.

Output valid JSON only. No markdown fences."""


REVIEW_USER = """\
Review this manuscript and check for:

1. TERMINOLOGY CONSISTENCY:
   - Is every key term annotated with Chinese on first occurrence?
   - Is the same English term always paired with the same Chinese?
   - List any terms that appear untranslated or inconsistently translated.

2. CROSS-REFERENCE INTEGRITY:
   - Do chapters reference each other correctly?
   - Are there repeated examples across chapters? Flag duplicates.
   - Does the Conclusion align with chapter content?

3. TRANSITION QUALITY:
   - Does each chapter's opening connect to the previous chapter's ending?
   - Rate each transition 1-5 and suggest improvements for any below 3.

4. FACTUAL SPOT-CHECK:
   - Flag any data, dates, or facts that seem wrong
   - Flag any claims that need citation/verification

5. READABILITY:
   - Flag any section >500 words without a quote, example, or visual break
   - Flag any jargon used without explanation

Output as JSON:
{{"terminology_issues": [...], "cross_reference_issues": [...], \
"transitions": [{{"from_ch": N, "to_ch": M, "score": 1-5, "suggestion": "..."}}], \
"factual_flags": [...], "readability_flags": [...], \
"overall_score": 1-10, "summary": "..."}}

MANUSCRIPT:
{manuscript}"""
