<div align="center">

# Hermeneus

### AI-Powered Multilingual Medical Report Explainer & Longitudinal Health Timeline

*Source-grounded laboratory extraction, deterministic range math, progressive 3-level explanations, and longitudinal report comparison — built with strict medical safety guardrails.*

[![CI/CD](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/actions/workflows/ci.yml/badge.svg)](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/actions/workflows/ci.yml)
![Backend](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.13-009688?logo=fastapi&logoColor=white)
![Frontend](https://img.shields.io/badge/Frontend-React%2019%20%7C%20Vite%208%20%7C%20Tailwind%204-2563EB?logo=react&logoColor=white)
![Database](https://img.shields.io/badge/Database-SQLite%20%7C%20PostgreSQL%2016-336791?logo=postgresql&logoColor=white)
![Languages](https://img.shields.io/badge/Languages-English%20%7C%20हिन्दी%20%7C%20ગુજરાતી-6366F1)
![Tests](https://img.shields.io/badge/Tests-170%20Backend%20%7C%2056%20Frontend-16A34A)

> **Medical Disclaimer:** Hermeneus is an **educational software platform only**. It does **not** provide medical diagnoses, prescriptions, dosages, or treatment recommendations. Always review laboratory results with a qualified healthcare clinician.

</div>

---

## Table of Contents

- [Why Hermeneus](#why-hermeneus)
- [Core Capabilities](#core-capabilities)
- [System Architecture](#system-architecture)
- [3-Level Progressive Explanation Engine](#3-level-progressive-explanation-engine)
- [AI Provider Waterfall & Anti-Hallucination Safety](#ai-provider-waterfall--anti-hallucination-safety)
- [Health Timeline & Report Comparison](#health-timeline--report-comparison)
- [Security, Privacy & Data Handling](#security-privacy--data-handling)
- [Project Structure](#project-structure)
- [API Reference](#api-reference)
- [Local Development Setup](#local-development-setup)
- [Testing & Quality Verification](#testing--quality-verification)
- [Free-Tier Deployment Architecture](#free-tier-deployment-architecture)
- [Known Limitations](#known-limitations)

---

## Why Hermeneus

Laboratory reports are dense, inconsistent across formats, and difficult to interpret without clinical training. Generic LLM wrappers often hallucinate values, alter units, fabricate reference intervals, or confuse unrelated specimen types.

**Hermeneus separates extraction, math, and explanation into strict, verifiable layers:**

1. **Deterministic Extraction First** — Structured parameters, units, printed reference intervals, laboratory flags, specimen context, and source locations are extracted into a unified intermediate representation across six document formats.
2. **Deterministic Range & XAI Math Second** — Exact `Decimal`-based comparisons compute distances and percentage deviations against bounded (`13.0–17.0`) and one-sided (`<130`, `>=40`) intervals **before** any AI model is called.
3. **Validated Educational Explanation Third** — Every AI-generated or cached explanation must pass strict numerical, unit, language-script, specimen, and medical-safety validation. If external providers fail or violate safety checks, a deterministic local fallback delivers all three explanation levels instantly.

---

## Core Capabilities

| Capability | Highlights |
|---|---|
| **Multi-Format Upload** | Supports **`.pdf`**, **`.docx`**, **`.doc`**, **`.txt`**, **`.rtf`**, and **`.odt`** with MIME/signature checks, ZIP-bomb guards, path-traversal protection, and bounded `10 MB` streaming uploads. |
| **TXT Pipe-Delimited Tables** | Reconstructs pipe/tab-delimited lab tables (including empty trailing columns, Markdown separators, header synonyms, soft-wrapped rows, and mixed narrative text) while rejecting arbitrary prose pipes. |
| **3-Level Progressive Explanations** | Every parameter is explained across **Level 1 (Explain Like I'm Five)**, **Level 2 (Exact Report Math & Bounds)**, and **Level 3 (Deep Scientific & Biological Mechanism)** plus unit decoding and same-report sibling panels. |
| **Broad Analyte Coverage** | Dedicated multilingual biological profiles covering CBC & differentials (`MCV`, `MCH`, `MCHC`, `RDW`, `ESR`, `MPV`, `PDW`, `PCT`), biochemistry (`HbA1c`, `Bilirubin`, `ALP`, `GGT`, `Albumin`, `Globulin`, `Uric Acid`, electrolytes, `Calcium`), iron & vitamins (`Ferritin`, `Iron`, `TIBC`, `Transferrin`, `Vitamin D`, `B12`, `Folate`), coagulation (`PT`, `INR`, `aPTT`, `D-Dimer`, `Fibrinogen`), inflammation (`CRP`), thyroid, lipids, and urinalysis. |
| **Multilingual Experience** | Full UI, validation, deterministic XAI, and progressive explanations in **English (`en`)**, **Hindi (`hi` — Devanagari)**, and **Gujarati (`gu` — Gujarati script)** with strict requested-script checks. |
| **Health Timeline & Comparison** | Longitudinal multi-report comparison using safe parameter matching, unit/specimen/methodology compatibility guards, `Decimal` delta math, zero-baseline protection, interactive SVG trend charts, and 8-category non-comparable explanations. |
| **Dual Database Support** | Runs seamlessly on **SQLite (WAL)** for local development/testing and **PostgreSQL (`psycopg` + `psycopg-pool`)** for persistent production/free-tier hosting via `DATABASE_URL`. |
| **Private File Storage** | User-isolated local storage (`0700`/`0600`) by default, or private **Supabase Storage** (`STORAGE_BACKEND=supabase`) with short-lived signed URLs (`30–600s`) and zero public report URLs. |
| **Intentional Light & Dark Mode** | System-aware theme persistence with accessible contrast, keyboard controls, and verified responsiveness down to **`346 × 800`** mobile viewports. |

---

## System Architecture

```mermaid
flowchart LR
    subgraph Client["Frontend (React 19 + Vite 8 + Tailwind 4)"]
        UI["Pages: Landing · Auth · Dashboard · Upload · Results · History · Timeline"]
        I18N["Localization (en / hi / gu) & Theme (Light / Dark)"]
    end

    subgraph API["Backend (FastAPI + Uvicorn)"]
        AUTH["Auth & RBAC (scrypt + HttpOnly HS256 JWT + DB Sessions)"]
        EXT["Multi-Format Extractor (PDF · DOCX · DOC · TXT · RTF · ODT)"]
        XAI["Deterministic XAI Engine (Decimal Math & Panel Synthesis)"]
        VAL["Strict Anti-Hallucination & Safety Validator"]
        TIME["Health Timeline & Compatibility Engine"]
    end

    subgraph Data["Persistence Layer"]
        DB[("SQLite (Local) / PostgreSQL 16 (Cloud)")]
        OBJ[("Private Local Disk / Supabase Private Bucket")]
    end

    subgraph AI["AI Explanation Waterfall"]
        PROV["Sarvam → Gemini → Groq → OpenRouter → Cerebras → Hugging Face"]
        DET["LocalDeterministicProvider (3-Level Fallback)"]
    end

    UI -->|"/api/* (Credentials: include)"| AUTH
    AUTH --> EXT
    AUTH --> TIME
    EXT --> DB
    EXT --> OBJ
    XAI --> VAL
    PROV --> VAL
    DET --> VAL
    VAL --> DB
```

---

## 3-Level Progressive Explanation Engine

Hermeneus avoids generic dictionary definitions by anchoring every explanation to the user's **exact extracted measurement**:

| Level | Purpose | Example (`Hemoglobin = 13.4 g/dL`, printed range `13.0–17.0 g/dL`) |
|---|---|---|
| **Level 1 — Explain Like I'm Five** | Zero-knowledge analogy explaining what the test is and why the body needs it. | Everyday oxygen-delivery analogy inside red blood cells. |
| **Level 2 — Understand My Actual Report** | Exact value, unit, reference interval, distances from bounds, and lab flag vs calculated status. | Explicitly reports `13.4 g/dL` is `0.4 g/dL` above `13.0` and `3.6 g/dL` below `17.0`, plus compatible same-report peers (`RBC`, `PCV`, `MCV`, `MCH`). |
| **Level 3 — Deep Scientific Understanding** | Organs/cells, physiological mechanisms, factors affecting interpretation, and non-diagnostic limits. | Bone-marrow synthesis, oxygen transport physiology, influencing factors, verified source citations, and explicit clinical limitations. |

---

## AI Provider Waterfall & Anti-Hallucination Safety

```text
Sarvam AI (Primary) → Gemini → Groq → OpenRouter → Cerebras → Hugging Face → LocalDeterministicProvider
```

- **Smart Error Classification**: Distinguishes transient `429` rate limits (bounded backoff + `Retry-After`) from permanent `429` quota exhaustion (no wasted retries, triggers cooldown), `401/403` auth errors, `402` account/tier limits, `5xx`/timeouts, and malformed JSON.
- **Adaptive `HTTP 413` Chunk Splitting**: Automatically halves oversized parameter batches recursively when a provider rejects payload size (`413`), and advances to the next provider when a single parameter exceeds the limit.
- **Circuit Breaker & Telemetry**: Tracks per-provider health and cooldowns without exposing API keys or sensitive report payloads in logs.
- **Strict Attribution**: UI badges explicitly distinguish **Newly generated (live AI)**, **Cached**, and **Evidence-based local explanation (deterministic fallback)** — never presenting fallback prose as live external AI.
- **Validation Gate**: Rejects invented numbers, altered units/flags/ranges, unsupported specimen claims (e.g., `WBC` with `unknown` specimen stays safely withheld), wrong-language prose, prompt injections, and diagnostic/prescriptive phrasing.

---

## Health Timeline & Report Comparison

- **Chronological Ordering**: Uses verified laboratory/report dates — never silently substitutes upload dates when clinical dates are missing or ambiguous.
- **Safe Parameter Matching**: Checks canonical identity, normalized name, compatible units, specimen context, and methodology before comparing values.
- **Zero-Baseline & Interval Safety**: Computes `Decimal` absolute and percentage changes while marking undefined zero-baseline percentages unavailable and hiding misleading shared reference bands when intervals differ.
- **Clear Non-Comparable Diagnostics**: Explains *why* excluded results cannot be compared across 8 structured categories (single observation, incompatible units, specimen mismatch, method mismatch, qualitative result, missing/ambiguous date, invalid value, duplicate conflict).
- **Neutral Medical Direction**: Distinguishes *increased / decreased / unchanged* numerically without claiming an increase is automatically clinically "good" or "bad."

---

## Security, Privacy & Data Handling

- **Password Hashing**: Memory-hard `scrypt` (`N=16384, r=8, p=1`) with unique 16-byte random salts.
- **Session Management**: `HttpOnly` HS256 JWT cookies backed by SHA-256 `jti` hashes in the `sessions` table with instant server-side revocation on logout and password change.
- **IDOR & User Isolation**: Every report, explanation, dashboard, upload, delete, and timeline query scopes strictly by authenticated `user_id`, returning `404` on foreign IDs.
- **HTTP Hardening**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, and `Cache-Control: no-store, private` on sensitive `/api/*` routes. OpenAPI `/docs` and `/redoc` default to disabled when `APP_ENV=production`.
- **Upload Security**: Extension + MIME + magic-byte validation, ZIP member path-traversal rejection, `50 MB / 500 entry` archive expansion cap, `10 MB` streaming size cap, and atomic temp-file writes.
- **External AI Data Transmission**: When external AI providers are enabled, **only extracted parameter names, values, units, reference intervals, flags, and specimen context** are transmitted over HTTPS (never account emails, passwords, or session cookies).
- **Secret Hygiene**: `.env`, `.env.*` (except `.env.example`), `*.db`, `backend/data/`, `.venv/`, and `node_modules/` are gitignored. No secrets are stored in `localStorage` or frontend bundles.

---

## Project Structure

```text
.
├── .github/workflows/ci.yml      # GitHub Actions CI (pytest + PostgreSQL 16, npm test, lint, build, Docker)
├── DEPLOYMENT.md                 # Deployment, backup, PostgreSQL migration & rollback guide
├── docker-compose.yml            # Hardened single-node Compose stack (healthchecks, limits, non-root)
├── render.yaml                   # Free-tier Render Blueprint for FastAPI backend
├── backend/
│   ├── Dockerfile                # Non-root Python 3.13-slim container honoring $PORT
│   ├── pytest.ini                # Pytest pythonpath configuration
│   ├── requirements.txt          # Python dependencies (FastAPI, psycopg, pdfplumber, python-docx, etc.)
│   ├── .env.example              # Safe environment variable template
│   ├── app/
│   │   ├── main.py               # App lifespan, logging, CORS, security headers, /api/health & /api/ready
│   │   ├── core/                 # Config validation, scrypt/JWT security, anti-spoof rate limiter
│   │   ├── db/database.py        # Dual SQLite/PostgreSQL adapter, pooling & advisory-locked migrations
│   │   ├── routes/               # auth, dashboard, upload, reports, explanations, timeline
│   │   ├── schemas/              # Pydantic v2 request/response contracts
│   │   └── services/             # extractors, parser, XAI, 3-level profiles, AI waterfall, validator, storage
│   └── tests/                    # 170 automated unit, benchmark, security, multiformat & PostgreSQL tests
└── frontend/
    ├── Dockerfile                # Multi-stage non-root nginx-unprivileged container
    ├── nginx.conf                # Gzip, immutable /assets caching, /healthz, SPA fallback & /api proxy
    ├── vercel.json               # Vercel SPA rewrite rules
    ├── public/_redirects         # Cloudflare Pages SPA fallback rules
    ├── .env.example              # Optional VITE_API_BASE_URL template
    └── src/
        ├── pages/                # Landing, Auth, Dashboard, Upload, Results, History, Timeline, Settings
        ├── components/           # ExplanationPanel, TimelineTrendChart, Navbar, etc.
        └── utils/                # API client, unit formatting, localization (en/hi/gu), theme, validation
```

---

## API Reference

| Group | Method | Endpoint | Auth | Purpose |
|---|---|---|---|---|
| **Health** | `GET` | `/api/health` | Public | Database liveness probe |
| **Health** | `GET` | `/api/ready` | Public | Readiness probe (DB + writable storage) |
| **Auth** | `POST` | `/api/auth/register` | Public | Create account and issue `HttpOnly` session cookie |
| **Auth** | `POST` | `/api/auth/login` | Public | Authenticate user and start persistent session |
| **Auth** | `POST` | `/api/auth/logout` | Public | Revoke active session server-side & clear cookie |
| **Auth** | `GET` | `/api/auth/me` | Required | Return current authenticated user profile |
| **Auth** | `PATCH` | `/api/auth/profile` | Required | Update name / email |
| **Auth** | `POST` | `/api/auth/change-password` | Required | Rotate password and revoke prior sessions |
| **Auth** | `DELETE` | `/api/auth/account` | Required | Permanently delete account, reports, and private files |
| **Dashboard** | `GET` | `/api/dashboard` | Required | Aggregated metrics, recent reports & activity log |
| **Upload** | `POST` | `/api/reports/upload` | Required | Upload, validate, extract, and persist report |
| **Reports** | `GET` | `/api/reports` | Required | Paginated, searchable, sortable report history |
| **Reports** | `GET` | `/api/reports/{report_id}` | Required | Full extracted report (user-isolated) |
| **Reports** | `DELETE` | `/api/reports/{report_id}` | Required | Delete report & private stored file |
| **XAI / AI** | `GET` | `/api/reports/{report_id}/xai` | Required | Immediate deterministic Layer-1 XAI + cached AI |
| **XAI / AI** | `GET` | `/api/reports/{report_id}/explanation` | Required | Retrieve cached explanation (`?parameter=&language=`) |
| **XAI / AI** | `POST` | `/api/reports/{report_id}/explain` | Required | Generate or regenerate validated 3-level explanation |
| **Ops** | `GET` | `/api/ai/providers/status` | Admin | Provider health & circuit-breaker diagnostics |
| **Timeline** | `GET` | `/api/reports/timeline/reports` | Required | List user reports with date verification status |
| **Timeline** | `POST` | `/api/reports/timeline/compare` | Required | Compare 2+ user reports with safety guards |
| **Timeline** | `POST` | `/api/reports/timeline/explain` | Required | Safety-validated summary of observed changes |

---

## Local Development Setup

### Prerequisites
- **Python 3.13+**
- **Node.js 22+** and `npm`
- *(Optional)* `tesseract` for scanned PDF OCR, `soffice` (LibreOffice) for legacy `.doc` conversion on Linux, and local PostgreSQL 16 for running the PostgreSQL integration suite.

### 1. Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Add optional free AI keys; works offline via local fallback
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend
```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173
```

Open **`http://127.0.0.1:5173`**. Vite automatically proxies `/api/*` to `http://127.0.0.1:8000`.

---

## Testing & Quality Verification

```bash
# Backend (170 tests: extraction, benchmarks, security, AI waterfall, XAI, timeline, PostgreSQL)
cd backend
.venv/bin/python -m pytest -q

# Optional: run PostgreSQL integration test against an existing Postgres server
POSTGRES_TEST_URL=postgresql://postgres:postgres@127.0.0.1:5432/hermeneus_test \
  .venv/bin/python -m pytest tests/test_postgresql_integration.py -v

# Frontend (56 unit tests, ESLint, production Vite build)
cd frontend
npm test && npm run lint && npm run build
```

All checks run automatically on every push and pull request to `main` via [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (including a live `postgres:16-alpine` service container and Docker image build validation).

---

## Free-Tier Deployment Architecture

Hermeneus is pre-configured for a **₹0/month (\$0/month)** free-tier staging architecture:

| Layer | Service | Config File | Free-Tier Notes |
|---|---|---|---|
| **Frontend** | Cloudflare Pages / Vercel | `frontend/public/_redirects`, `frontend/vercel.json` | Automatic free HTTPS & SPA routing; set `VITE_API_BASE_URL` |
| **Backend** | Render Free Web Service | `render.yaml` | 512 MB RAM, sleeps after 15 min idle, ephemeral local disk |
| **Database** | Supabase Free PostgreSQL | `DATABASE_URL` (`psycopg_pool`, max `5`) | 500 MB DB; pauses after 7 days idle |
| **File Storage** | Supabase Storage (Private) | `STORAGE_BACKEND=supabase` | 1 GB private bucket, signed URLs only |
| **CI/CD** | GitHub Actions | `.github/workflows/ci.yml` | Runs tests, lint, build & Docker validation |

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed Docker Compose, PostgreSQL migration/rollback, backup, and production hardening instructions.

---

## Known Limitations

- **Scanned PDF OCR**: Optional `tesseract` + `pytesseract` integration; when unavailable, scanned-only PDFs fail explicitly with `scanned_pdf_no_ocr` rather than fabricating data.
- **Legacy `.doc` on Linux**: Requires LibreOffice (`soffice`) inside the host/container environment (macOS falls back to `textutil`).
- **Rate Limiter Scope**: Sliding-window counters in `rate_limit.py` are in-memory per process (`--workers 1`); multi-replica scaling requires Redis.
- **External AI Quotas**: Free-tier external providers may return `429`, `413`, `402`, `503`, or timeout errors; Hermeneus falls back to validated 3-level deterministic local explanations.
- **Regulatory Review**: Do not upload real patient PHI to third-party free tiers without completing applicable legal, privacy, and compliance reviews (e.g., HIPAA / DPDP / GDPR).

---

<div align="center">

Built with strict grounding, transparency, and respect for clinical safety.

</div>
