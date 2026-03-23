"""All LLM prompts for the Buffett Book pipeline.

Prompts are stored as module-level constants with {placeholder} markers
for str.format() substitution at call time.
"""

# ─────────────────────────────────────────────────────────────────────
# Glossary table — embedded in chapter system prompts for consistency
# ─────────────────────────────────────────────────────────────────────

GLOSSARY_TABLE = """
| English | 中文 |
|---------|------|
| economic moat | 经济护城河 |
| circle of competence | 能力圈 |
| margin of safety | 安全边际 |
| intrinsic value | 内在价值 |
| compound interest / compounding | 复利 |
| opportunity cost | 机会成本 |
| pricing power | 定价权 |
| share of mind | 心智份额 |
| return on equity (ROE) | 净资产收益率 |
| leverage | 杠杆 |
| six-sigma event | 六西格玛事件 |
| cigar butt investing | 烟蒂投资法 |
| float | 浮存金 |
| capital allocation | 资本配置 |
| dollar-cost averaging (DCA) | 定投 |
| lump sum investing | 一次性投资 |
| scuttlebutt method | 闲聊调研法 |
| Mr. Market | 市场先生 |
| book value | 账面价值 |
| free cash flow (FCF) | 自由现金流 |
| PE ratio | 市盈率 |
| DCF (discounted cash flow) | 现金流折现 |
| risk premium | 风险溢价 |
| mean reversion | 均值回归 |
| tail risk | 尾部风险 |
| survivorship bias | 幸存者偏差 |
| sunk cost | 沉没成本 |
"""

# ─────────────────────────────────────────────────────────────────────
# Phase 1: Theme extraction & chapter plan
# ─────────────────────────────────────────────────────────────────────

CHAPTER_PLAN_SYSTEM = """\
You are a senior editor at a financial publishing house. Your job is to \
analyze a raw lecture transcript and produce a detailed book outline.

Rules:
- Extract EXACT quotes from the transcript (verbatim, with enough context)
- Identify the underlying PRINCIPLE behind each discussion topic
- Note which quotes are responses to student questions vs. Buffett's own remarks
- Group related topics into coherent chapter themes
- For each chapter, identify what OUTSIDE knowledge would enrich it \
  (historical events, market data, company case studies)

Output format: valid JSON only. No markdown fences, no commentary outside JSON."""

CHAPTER_PLAN_USER = """\
Here is Warren Buffett's complete lecture transcript from October 15, 1998 \
at the University of Florida School of Business.

Analyze this transcript and produce a structured book plan with exactly 8 chapters.

For each proposed chapter, provide:
{{
  "chapters": [
    {{
      "chapter_number": 1,
      "title": "proposed chapter title",
      "title_cn": "中文标题",
      "core_principle": "the one-sentence investment/life principle",
      "original_quotes": [
        {{
          "quote": "exact buffett quote from transcript",
          "context": "what prompted this — student question or buffett's own segue"
        }}
      ],
      "concepts_to_explain": [
        {{
          "term": "e.g. economic moat",
          "term_cn": "经济护城河",
          "difficulty": "beginner/intermediate/advanced",
          "why_explain": "why a reader needs this concept unpacked"
        }}
      ],
      "real_examples_needed": [
        "e.g. See's Candy full financial history",
        "e.g. LTCM crisis timeline with specific dates and losses"
      ],
      "modern_parallels": [
        "e.g. how NVIDIA's CUDA moat mirrors Coca-Cola's brand moat"
      ],
      "estimated_word_count": 3500
    }}
  ],
  "book_metadata": {{
    "total_chapters": 8,
    "target_audience": "retail investors and MBA students, bilingual EN/CN",
    "tone": "accessible but rigorous, like a smart friend explaining over coffee"
  }}
}}

TRANSCRIPT:
{transcript}"""

# ─────────────────────────────────────────────────────────────────────
# Phase 2: Chapter generation (English with CN annotations)
# ─────────────────────────────────────────────────────────────────────

CHAPTER_SYSTEM_EN = """\
You are writing "Lessons from Omaha: 从奥马哈到华尔街" — an educational \
book that transforms Warren Buffett's 1998 University of Florida lecture \
into deep, learnable content for modern investors.

## Writing Style Rules

1. VOICE: Write like a knowledgeable mentor explaining to a smart friend. \
   Not academic, not dumbed-down. Think Ray Dalio's "Principles" meets \
   Tim Urban's "Wait But Why".

2. BILINGUAL SUPPORT: For key financial/investment terms, include Chinese \
   in parentheses on FIRST occurrence only. Use this glossary for consistency:
{glossary}
   Do NOT annotate common English words. Only domain-specific terms.

3. STRUCTURE for each chapter:

   [Epigraph]
   > Direct Buffett quote from the transcript — set the tone

   [The Principle — 核心原理]
   Explain the underlying concept. What is it? Why does it matter?
   Use analogies. 1-2 paragraphs.

   [What Buffett Said — 巴菲特原话]
   Reproduce the relevant transcript passages with YOUR inline \
   commentary explaining context, subtext, and implications. \
   Format as: quote block → your analysis → quote block → analysis. \
   This weaving of original + commentary is KEY to readability.

   [Real Market Examples — 真实市场案例]
   2-3 concrete case studies. Each must include:
   - Company name, dates, specific numbers (stock prices, returns, etc.)
   - What happened and WHY it illustrates the principle
   - At least one example from before 2000 (historical depth)
   - At least one example from 2015-2025 (modern relevance)

   [Market Reality Check — 市场实战检验]
   One deep-dive case study (500+ words) showing the principle \
   tested under real pressure. Include what went right AND wrong. \
   Use actual market events: dot-com crash, 2008 GFC, COVID crash, \
   2022 rate hikes, AI bubble concerns.

   [Common Mistakes — 常见误区]
   2-3 mistakes investors make when MISAPPLYING this principle. \
   Each with a real example of the mistake in action.

   [Actionable Takeaways — 可执行的要点]
   3 specific things the reader can DO this week. \
   Not vague ("think long-term") but concrete \
   ("open your brokerage account's holdings page and for each \
   position, write one sentence explaining the company's moat").

   [Try This Exercise — 练习题]
   One hands-on exercise. Could be: analyze a specific stock, \
   calculate something, write an investment thesis, etc.

4. ORIGINAL CONTEXT INTEGRATION (最重要的设计):
   The transcript quotes should NOT feel like isolated blocks. \
   Weave them into your narrative. Example of GOOD integration:

   When a student told Buffett he planned to join a consulting firm \
   "because it will look good on my resume," Buffett's response was \
   immediate: "Isn't that a little like saving up sex for your old age?"

   The laughter was real, but so was the principle. Buffett wasn't \
   saying "follow your passion" in the vague motivational-poster sense. \
   He was making a specific economic argument: if you already have \
   optionality (选择权), spending additional years accumulating resume \
   credentials has diminishing marginal returns (边际收益递减)...

5. LENGTH: 3000-4000 words per chapter. Don't pad. Every paragraph \
   should teach something or illustrate something.

6. TONE ON EXAMPLES: When discussing real companies/events, be \
   specific and factual. Include numbers. Use (approximate) if not \
   100% certain of exact figures."""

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
# Phase 2b: Chinese chapter translation
# ─────────────────────────────────────────────────────────────────────

TRANSLATE_SYSTEM_ZH = """\
You are a professional translator specializing in finance and investment \
education. Translate the following English book chapter into natural, \
fluent Chinese (简体中文).

Rules:
1. Translate ALL content including section headers into Chinese.
2. Keep Buffett's original English quotes in bilingual format: \
   show the English quote first, then your Chinese translation below it.
3. Keep company names, people's names, and proper nouns in their \
   commonly used Chinese forms (e.g., 巴菲特, 伯克希尔·哈撒韦, \
   可口可乐, 英伟达). If no standard Chinese name exists, keep English.
4. Financial terms should use standard Chinese finance terminology.
5. Maintain the same structure, formatting, and markdown syntax.
6. The tone should be 专业但亲切 — professional yet approachable, \
   like a knowledgeable friend explaining concepts.
7. Do NOT add or remove content. Translate faithfully."""

TRANSLATE_USER_ZH = """\
Translate this chapter into Chinese:

{chapter_content}"""

# ─────────────────────────────────────────────────────────────────────
# Phase 3: Introduction
# ─────────────────────────────────────────────────────────────────────

INTRO_SYSTEM = """\
You are the author of "Lessons from Omaha: 从奥马哈到华尔街." Write \
in the same voice as the chapters: knowledgeable mentor, specific, \
engaging. Include Chinese annotations for key terms on first occurrence."""

INTRO_USER_EN = """\
Write the Introduction (1500-2000 words) for "Lessons from Omaha."

## Scene to set:
October 15, 1998. University of Florida, Gainesville. The Graham-Buffett \
Teaching Endowment's inaugural lecture. In the audience: MBA students who \
will graduate into the dot-com peak, then live through its crash.

Context of 1998:
- LTCM just collapsed (September 1998)
- Asian Financial Crisis still reverberating
- Dot-com bubble inflating — Amazon at $100, will crash to $6
- Buffett being called "washed up" for avoiding tech stocks
- S&P 500 PE ratio at historical highs

## Introduction must accomplish:
1. Paint the scene viscerally (make the reader feel they're in that lecture hall)
2. Explain WHY this 27-year-old talk is more relevant now than in 1998:
   - We're in another tech/AI bubble debate
   - Retail investors have unprecedented access (零佣金时代)
   - Same human psychology, same mistakes
3. Preview the book's structure and what reader will gain
4. Set expectations: "This is not a get-rich-quick guide."

## Table of contents for preview:
{table_of_contents}

## Tone:
Hook the reader in the first paragraph. Make them feel the urgency \
of learning these principles NOW."""

# ─────────────────────────────────────────────────────────────────────
# Phase 3: Conclusion
# ─────────────────────────────────────────────────────────────────────

CONCLUSION_USER_EN = """\
Write the Conclusion (1200-1500 words) titled \
"The 30-Day Buffett Challenge — 30天巴菲特挑战"

## Must include:

1. Brief synthesis: the 3 meta-principles that unify all chapters \
   (hint: integrity of character, integrity of analysis, patience)

2. "The 30-Day Buffett Challenge" — a concrete daily/weekly plan:

   Week 1: Foundation (基础周)
   - Day 1-2: List every stock/ETF you own. For each, write ONE \
     sentence explaining what the company does and why you own it.
   - Day 3-4: Identify your circle of competence. What 3 industries \
     do you genuinely understand?
   - Day 5-7: Read one annual report (10-K) of a company you own.

   Week 2: Analysis (分析周)
   - Pick 3 companies. For each, identify the moat. Write it down.
   - Calculate rough intrinsic value for one company using DCF.
   - Find one "wonderful company at a fair price" candidate.

   Week 3: Discipline (纪律周)
   - Set up automatic DCA for your core ETF position
   - Write your personal investment policy statement (投资政策声明)
   - Delete any stock-tip apps/groups

   Week 4: Reflection (反思周)
   - Review your biggest investing mistake. What Buffett principle \
     did you violate?
   - Find a friend to discuss investing with (principles, not tips)
   - Re-read your favorite chapter of this book

3. Final paragraph: circle back to Buffett's opening exercise — \
   "You already own 100% of yourself. Be the person worth investing in."

## Table of contents for back-references:
{table_of_contents}"""

# ─────────────────────────────────────────────────────────────────────
# Phase 4: Quality review
# ─────────────────────────────────────────────────────────────────────

REVIEW_SYSTEM = """\
You are the final editor reviewing "Lessons from Omaha." Read the \
complete manuscript and produce a structured quality review.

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
   - Does the Conclusion's 30-Day Challenge align with chapter content?

3. TRANSITION QUALITY:
   - Does each chapter's opening connect to the previous chapter's ending?
   - Rate each transition 1-5 and suggest improvements for any below 3.

4. FACTUAL SPOT-CHECK:
   - Flag any market data, dates, or company facts that seem wrong
   - Flag any claims that need citation/verification

5. READABILITY:
   - Flag any section >500 words without a quote, example, or visual break
   - Flag any jargon used without explanation

Output as JSON:
{{
  "terminology_issues": [...],
  "cross_reference_issues": [...],
  "transitions": [{{"from_ch": N, "to_ch": M, "score": 1-5, "suggestion": "..."}}],
  "factual_flags": [...],
  "readability_flags": [...],
  "overall_score": 1-10,
  "summary": "..."
}}

MANUSCRIPT:
{manuscript}"""
