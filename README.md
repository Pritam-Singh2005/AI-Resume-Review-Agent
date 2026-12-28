# Resume Review Agent

An LLM agent that reviews a resume by calling tools, with a guardrail that rejects
rewrites containing invented numbers or lines that are not in the resume.

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    # put a free key from console.groq.com in .env
    streamlit run app.py

Tests: `python -m pytest`

## How it works
parser.py (file to text) → agent.py (tool loop) ⇄ tools.py (checks) → app.py (UI)

## Limitations
- Scanned PDFs have no text to read (no OCR).
- Section detection relies on common English headings.
- Scores are model judgement and vary between runs.
- Free API tiers have low rate limits, so a run may pause and retry.
