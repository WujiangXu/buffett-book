# Buffett Book Generator

Multi-phase pipeline that transforms Warren Buffett's 1998 University of Florida lecture into a bilingual educational book using Claude Opus on AWS Bedrock.

## Output

Two book versions (~39K words EN / ~105K chars ZH):

- **English** — with Chinese annotations for key financial terms, e.g. "economic moat (经济护城河)"
- **Chinese** — full translation with bilingual Buffett quotes

## Pipeline Phases

```
PDF (LlamaParse) → Chapter Plan → 8 Chapters (EN) → Translate (ZH)
                                → Intro + Conclusion → Quality Review → Assemble
```

| Phase | What | API Calls |
|-------|------|-----------|
| 0 | PDF download + text extraction (LlamaParse) | 0 (API, not LLM) |
| 1 | Theme extraction → chapter plan JSON | 1 |
| 2 | 8 English chapters + 8 Chinese translations | 16 |
| 3 | Introduction + Conclusion (EN + ZH) | 4 |
| 4 | Quality review | 1 |
| 5 | Final assembly | 0 |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Set API keys
export LLAMA_CLOUD_API_KEY="llx-..."   # for PDF extraction
export AWS_ACCESS_KEY_ID="..."          # for Bedrock Opus
export AWS_SECRET_ACCESS_KEY="..."
export AWS_DEFAULT_REGION="us-west-2"

# Run full pipeline
python -m buffett_book

# Resume from a specific phase
python -m buffett_book --from-phase chapters

# Reset and start fresh
python -m buffett_book --reset
```

## Project Structure

```
buffett-book/
├── buffett_book/              # Python package
│   ├── run_pipeline.py        # Main orchestrator (6 phases)
│   ├── config.py              # Model, paths, constants
│   ├── llm_utils.py           # litellm wrapper for Bedrock routing
│   ├── pdf_extractor.py       # Phase 0: PDF → text via LlamaParse
│   ├── chapter_generator.py   # Phase 1-2: plan + chapters
│   ├── bookends_generator.py  # Phase 3: intro + conclusion
│   ├── quality_reviewer.py    # Phase 4: consistency check
│   ├── assembler.py           # Phase 5: stitch final .md books
│   ├── checkpoint.py          # JSON checkpoint for crash-safe resume
│   └── prompts.py             # All LLM prompt templates + glossary
├── input/                     # PDF source (auto-downloaded)
├── output/                    # Generated content
│   ├── chapters/              # Individual chapter .md files
│   └── final/                 # Assembled books
│       ├── buffett_book_en.md
│       └── buffett_book_zh.md
├── requirements.txt
└── README.md
```

## Source

PDF transcript: [tilsonfunds.com/BuffettUofFloridaspeech.pdf](https://tilsonfunds.com/BuffettUofFloridaspeech.pdf)
