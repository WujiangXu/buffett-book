# PDF-to-Book Generator

Multi-phase pipeline that transforms **any PDF** (lecture, paper, interview) into a bilingual educational book (English + Chinese) using Claude Opus on AWS Bedrock.

## How It Works

```
PDF → LlamaParse → Chapter Plan → 8 Chapters (EN) → Translate (ZH)
                                 → Intro + Conclusion → Quality Review → Assemble
```

Each book is configured via a YAML file (`book_*.yaml`) that specifies the source material, book metadata, domain context, and bilingual glossary.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export LLAMA_CLOUD_API_KEY="llx-..."
export AWS_ACCESS_KEY_ID="..."
export AWS_SECRET_ACCESS_KEY="..."
export AWS_DEFAULT_REGION="us-west-2"
```

## Usage

```bash
# Run with the Buffett lecture config (default)
python -m buffett_book --config book_buffett.yaml

# Use your own PDF + config
python -m buffett_book --config my_book.yaml

# Resume from a specific phase
python -m buffett_book --config my_book.yaml --from-phase chapters

# Reset and start fresh
python -m buffett_book --config my_book.yaml --reset
```

## Book Config Format

Create a YAML file for your source material:

```yaml
source:
  pdf_url: "https://example.com/lecture.pdf"  # or pdf_path for local
  type: lecture          # lecture | paper | interview | book
  author: "Speaker Name"
  date: "March 15, 2025"
  location: "MIT, Cambridge"
  event: "Annual CS Lecture"

book:
  title_en: "Your Book Title"
  title_zh: "中文书名"
  slug: "my_book"        # output filename prefix
  num_chapters: 8
  target_audience: "CS students and engineers"
  tone: "accessible but rigorous"
  domain: "computer science and AI"

context: |
  Background context for the introduction...

glossary:
  neural network: 神经网络
  gradient descent: 梯度下降
  # ... domain-specific terms
```

See `book_buffett.yaml` for a complete example.

## Project Structure

```
buffett-book/
├── book_buffett.yaml          # Example config (Buffett 1998 lecture)
├── buffett_book/              # Python package
│   ├── run_pipeline.py        # Main orchestrator (6 phases)
│   ├── config.py              # LLM constants + YAML loader
│   ├── prompts.py             # Template functions (populated from YAML)
│   ├── llm_utils.py           # litellm wrapper for Bedrock routing
│   ├── pdf_extractor.py       # Phase 0: PDF → text
│   ├── chapter_generator.py   # Phase 1-2: plan + chapters
│   ├── bookends_generator.py  # Phase 3: intro + conclusion
│   ├── quality_reviewer.py    # Phase 4: consistency check
│   ├── assembler.py           # Phase 5: stitch final books
│   └── checkpoint.py          # Crash-safe resume
├── input/                     # PDF source (auto-downloaded)
├── output/                    # Generated content
│   └── final/                 # {slug}_en.md + {slug}_zh.md
└── requirements.txt
```
