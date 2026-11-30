# ScopeGuard

AI assistant that reads a freelancer's contract and client messages, flags out-of-scope requests with verified clause citations, estimates extra hours/price, and drafts polite replies and change orders.

> ScopeGuard is an AI assistant, not a lawyer. Nothing is sent without human approval.

## Quick Start

1. **Configure environment**
   ```bash
   cp .env.example .env
   # Add your GROQ_API_KEY in .env
   ```

2. **Start Postgres + pgvector**
   ```bash
   docker compose up -d
   ```

3. **Run Backend (FastAPI)**
   ```bash
   cd backend
   uv venv --python 3.12 && uv pip install -e ".[dev]"
   .venv/bin/uvicorn main:app --reload
   ```
   *(Optional: `brew install tesseract` for OCR fallback on scanned PDFs.)*

4. **Run Frontend (React + Vite)**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Open http://localhost:5173

## Tests & Evaluation

```bash
# Backend unit tests
cd backend && .venv/bin/pytest -v

# Evaluation scripts (require GROQ_API_KEY in .env)
backend/.venv/bin/python eval/eval_extraction.py
backend/.venv/bin/python eval/eval_classification.py --mode few_shot
backend/.venv/bin/python eval/eval_classification.py --mode zero_shot
backend/.venv/bin/python eval/eval_classification.py --no-retrieval
backend/.venv/bin/python eval/eval_classification.py --no-verifier
backend/.venv/bin/python eval/eval_effort.py
```
# Scopegaurd
