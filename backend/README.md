# Hermeneus Backend

FastAPI backend for **Hermeneus — AI-Powered Medical Report Explainer**.

## Current Scope
- `GET /api/health` — Backend health check.
- `POST /api/reports/upload` — Accepts `.docx` files in memory (max 10 MB), validates DOCX structure, extracts paragraph and table text via `python-docx`, and structures parameter records without fabricating missing fields or diagnoses.
- `POST /api/reports/{id}/explain` & `GET /api/reports/{id}/xai` — Deterministic XAI calculations paired with multi-provider AI educational explanations (`Sarvam AI` primary with fallback chain and local deterministic fallback) in English, Hindi, and Gujarati.

## Setup & Run

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## API Docs (Swagger UI)
- `http://127.0.0.1:8000/docs`

## Tests
```bash
cd backend
.venv/bin/pytest -v
```
