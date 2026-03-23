"""Phase 4: Quality review of the assembled manuscript."""

import json
import logging
import re

from .llm_utils import llm_call

from .config import MODEL, MAX_TOKENS, REVIEW_NOTES_PATH, OUTPUT_DIR
from .prompts import REVIEW_SYSTEM, REVIEW_USER

log = logging.getLogger(__name__)


def review_manuscript(manuscript: str) -> dict:
    """Run quality review on the full English manuscript."""
    log.info("Phase 4: Running quality review (%d chars) ...", len(manuscript))
    response = llm_call(
        model=MODEL,
        messages=[
            {"role": "system", "content": REVIEW_SYSTEM},
            {"role": "user", "content": REVIEW_USER.format(manuscript=manuscript)},
        ],
        temperature=0.2,
        max_tokens=MAX_TOKENS,
    )
    text = response.choices[0].message.content.strip()

    # Parse JSON from response
    try:
        review = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            review = json.loads(match.group())
        else:
            review = {"raw_response": text, "parse_error": True}

    REVIEW_NOTES_PATH.write_text(
        json.dumps(review, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    log.info("Review saved to %s", REVIEW_NOTES_PATH)

    score = review.get("overall_score", "?")
    log.info("Overall quality score: %s/10", score)
    return review
