<div align="center">

<img src="assets/hermeneus-banner.svg" alt="Hermeneus — AI-Powered Multilingual Medical Report Explainer" width="100%" />

<br />

[![CI/CD](https://img.shields.io/github/actions/workflow/status/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI%2FCD)](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/actions/workflows/ci.yml)
![Backend](https://img.shields.io/badge/FastAPI-Python%203.13-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Frontend](https://img.shields.io/badge/React%2019-Vite%208%20%7C%20Tailwind%204-2563EB?style=for-the-badge&logo=react&logoColor=white)
![Database](https://img.shields.io/badge/SQLite%20%7C%20PostgreSQL%2016-Dual%20Engine-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-226%20Passing-16A34A?style=for-the-badge&logo=pytest&logoColor=white)
![Cost](https://img.shields.io/badge/Staging%20Stack-%E2%82%B90%2Fmonth%20Free%20Tier-0F766E?style=for-the-badge)

<br />

**[Architecture](#-system-architecture)** ·
**[3-Level XAI](#-3-level-progressive-explanation-engine)** ·
**[AI Waterfall](#-7-layer-ai-waterfall--anti-hallucination-gate)** ·
**[Health Timeline](#-health-timeline--longitudinal-comparison)** ·
**[Quick Start](#-quick-start)** ·
**[API Docs](#-api-reference)** ·
**[Free Deployment](#-0month-free-tier-deployment)**

<br />

> **Educational Use Only:** Hermeneus explains laboratory report terminology, reference intervals, and observed numerical changes for **educational understanding**. It does **not** diagnose diseases, prescribe medications, recommend dosages, or replace a qualified clinician.

</div>

---

## Why Hermeneus Is Different

Most "AI report explainers" paste raw text into a single LLM prompt and hope for the best. **Hermeneus is engineered as a deterministic clinical-data pipeline first, and a multilingual AI explainer second.**

| Concern | Generic LLM Wrapper | Hermeneus |
|---|---|---|
| **Data Extraction** | Dumps raw text into prompts | Unified IR across **6 formats** (`PDF`, `DOCX`, `DOC`, `TXT`, `RTF`, `ODT`) with source provenance |
| **Range Math** | Lets the LLM guess numbers | Exact **`Decimal` calculations** for bounded (`13.0–17.0`) and one-sided (`<130`, `>=40`) intervals |
| **Hallucinations** | Unchecked prose | **Strict validation gate** rejects invented values, altered units/flags, wrong language & diagnostic claims |
| **Explanations** | Generic definitions | **3 progressive levels** anchored to your exact number, unit decoder & same-report sibling panels |
| **Provider Outages** | App breaks on `429`/`503` | **7-layer waterfall** with `HTTP 413` adaptive chunk halving + instant local 3-level fallback |
| **Languages** | English-only or mixed script | **English, हिन्दी (Devanagari), ગુજરાતી (Gujarati)** with strict requested-script validation |
| **Longitudinal Trends** | Blind name matching | Safe compatibility engine guarding units, specimens, methodologies & zero-baseline percentages |
| **Data Isolation** | Shared buckets / public URLs | `scrypt` + `HttpOnly` JWT + DB sessions + strict `user_id` scoping + private signed URLs |

---

## Feature Highlights

<table>
<tr>
<td width="50%" valign="top">

### Multi-Format Clinical Extraction
- **6 formats:** `.pdf`, `.docx`, `.doc`, `.txt`, `.rtf`, `.odt`
- **TXT Pipe Tables:** Handles empty trailing columns (`INR | 1.1 | | 0.8-1.2 |`), Markdown separators, header synonyms, soft-wrapped rows & mixed prose without false positives
- **Integrity Guards:** MIME + magic-byte validation, ZIP-bomb limit (`50 MB / 500 entries`), path-traversal rejection & `10 MB` streaming cap
- **Honest Limitations:** Scanned-only PDFs report `scanned_pdf_no_ocr` when Tesseract isn't installed instead of fabricating values

</td>
<td width="50%" valign="top">

### Multilingual 3-Level XAI Engine
- **40+ analyte profiles** across CBC & differentials, biochemistry, liver/renal panels, lipids, thyroid, iron studies, vitamins, coagulation (`PT`, `INR`, `aPTT`, `D-Dimer`, `Fibrinogen`), inflammation (`CRP`, `ESR`), and urinalysis
- **Native scripts:** English (`en`), Hindi (`hi`), Gujarati (`gu`)
- **Zero filler:** Every analyte explains *what it is, what the unit means, exact distance from bounds, related same-report results, biological mechanism,* and *clinical limits*

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Health Timeline & Comparison
- Compares 2+ reports chronologically using **verified report/collection dates**
- Enforces **unit, specimen & methodology compatibility** before plotting
- Safe `Decimal` deltas + undefined zero-baseline protection
- Interactive SVG trend charts with localized tooltips, theme support & **8-category non-comparable diagnostics**

</td>
<td width="50%" valign="top">

### Production-Grade Foundations
- **Dual DB engine:** SQLite WAL (local/dev) & **PostgreSQL 16** (`psycopg` + `psycopg-pool`, advisory-locked migrations)
- **Private storage:** Local restricted disk (`0700`/`0600`) or **Supabase Private Bucket** (`STORAGE_BACKEND=supabase`) with short-lived signed URLs (`30–600s`)
- **UI & Accessibility:** Intentional Light/Dark Mode, verified down to **`346 × 800`** mobile with zero horizontal overflow

</td>
</tr>
</table>

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend · React 19 + Vite 8 + Tailwind 4"]
        UI["Landing · Auth · Dashboard · Upload · Results · History · Timeline · Settings"]
        STATE["i18n (EN / HI / GU) · Theme (Light / Dark) · Dedup API Client"]
    end

    subgraph Edge["Proxy / TLS Layer"]
        NGX["Nginx (unprivileged) / Cloudflare Pages / Vercel"]
    end

    subgraph Backend["Backend · FastAPI + Uvicorn (Python 3.13)"]
        AUTH["Auth & Session Revocation\nscrypt · HS256 JWT · HttpOnly Cookie"]
        EXT["Multi-Format Extractor\nPDF · DOCX · DOC · TXT · RTF · ODT"]
        XAI["Deterministic XAI Engine\nDecimal Math · Panel Synthesis"]
        VAL["Anti-Hallucination & Safety Gate\nNumeric · Script · Specimen · Prompt-Injection"]
        TIME["Health Timeline Engine\nCompatibility Matrix · Delta Math"]
    end

    subgraph AI["7-Layer Explanation Waterfall"]
        P["Sarvam → Gemini → Groq → OpenRouter → Cerebras → Hugging Face"]
        FB["LocalDeterministicProvider\n(All 3 Levels Offline)"]
    end

    subgraph Store["Private Persistence"]
        DB[("SQLite (WAL) / PostgreSQL 16\nVersioned Advisory-Locked Migrations")]
        OBJ[("Local 0700 Disk / Supabase Private Bucket\nSigned URLs Only")]
    end

    UI --> STATE --> NGX
    NGX -->|"/api/* (credentials: include)"| AUTH
    AUTH --> EXT --> DB
    EXT --> OBJ
    AUTH --> TIME --> DB
    EXT --> XAI --> VAL
    P --> VAL
    FB --> VAL
    VAL --> DB
```

---

## End-to-End Request Pipeline

```mermaid
sequenceDiagram
    participant U as User Browser
    participant API as FastAPI Backend
    participant EXT as Format Extractor & Parser
    participant XAI as Deterministic XAI
    participant AI as AI Waterfall (6 Providers)
    participant VAL as Safety Validator
    participant DB as SQLite / PostgreSQL

    U->>API: POST /api/reports/upload (PDF/DOCX/DOC/TXT/RTF/ODT)
    API->>EXT: Signature + ZIP/MIME check → unified IR extraction
    EXT-->>API: Parameters, units, intervals, flags, specimen, provenance
    API->>DB: Persist report (user_id isolated) + private file
    API-->>U: Structured extraction response
    U->>API: POST /api/reports/{id}/explain (en | hi | gu)
    API->>XAI: Compute Decimal bounds, distances & sibling panels
    API->>AI: Send sanitized facts (never email/passwords/cookies)
    AI-->>VAL: Candidate JSON (or adaptive 413 split / fallback)
    VAL-->>API: Verify exact numbers, units, script & safety
    API->>DB: Cache validated explanation (source_data_sha256)
    API-->>U: 3-Level explanation + honest provider attribution
```

---

## 3-Level Progressive Explanation Engine

Using a real extracted example (**`Hemoglobin = 13.4 g/dL`**, printed range **`13.0–17.0 g/dL`**):

> **Level 1 · Explain Like I'm Five**
> *"Think of hemoglobin as tiny red delivery trucks packed inside your red blood cells. Made inside your bone marrow with iron, they pick up oxygen from your lungs and drop it off to your brain, muscles, and heart."*

> **Level 2 · Understand My Actual Report**
> *"Your actual result for **Hemoglobin is `13.4 g/dL`** against the printed interval **`13.0–17.0 g/dL`**. It sits inside that range — **`0.4 g/dL` above the lower limit (`13.0`)** and **`3.6 g/dL` below the upper limit (`17.0`)**. Same-report related results: `RBC Count`, `Hematocrit (PCV)`, `MCV`, `MCH`."*

> **Level 3 · Deep Scientific Understanding**
> *Covers oxygen-binding physiology, bone-marrow synthesis, mechanisms behind lower/higher values, influencing factors (hydration, age, sex, red-cell indices), verified source references, and explicit limitations of one isolated reading.*

Every parameter also includes an accessible **Unit Decoder** (`g/dL`, `mg/dL`, `mg/L`, `U/L`, `mmol/L`, `mEq/L`, `µmol/L`, `ng/mL`, `pg/mL`, `µg/dL`, `mm/hr`, `sec`, `mOsm/kg`, `fL`, `10^3/µL`, `/HPF`, `%`).

---

## 7-Layer AI Waterfall & Anti-Hallucination Gate

```text
1. Sarvam AI   →   2. Gemini   →   3. Groq   →   4. OpenRouter   →   5. Cerebras   →   6. Hugging Face   →   7. LocalDeterministicProvider
```

- **Exact Error Classification:** Separates transient `429` rate limits (bounded backoff + `Retry-After`) from permanent `429` quota exhaustion (no retry, cooldown), `401/403` auth errors, `402` tier limits, `5xx`, timeouts, and malformed JSON.
- **Adaptive `HTTP 413` Chunking:** Automatically halves oversized batches recursively and advances to the next provider if a single analyte exceeds payload limits.
- **Transparent Attribution:** Badges clearly mark **Newly generated (live AI)**, **Cached**, or **Evidence-based local explanation (deterministic fallback)** — never disguising fallback output as external AI.
- **Zero-Trust Validation:** Uploaded report text is treated strictly as untrusted data. Prompt injections inside documents cannot alter extracted numbers, leak API keys, or trigger diagnostic phrasing.

---

## Health Timeline & Longitudinal Comparison

- **Date Integrity:** Orders reports strictly by verified clinical/report dates (missing or ambiguous dates are flagged explicitly — upload timestamps are never silently substituted).
- **8 Non-Comparable Categories:** Single observation · Incompatible units · Different specimen types · Different laboratory methods · Qualitative results · Missing/ambiguous dates · Missing/invalid values · Duplicate/ambiguous entries.
- **Clinical Neutrality:** Reports numerical direction (`increased` / `decreased` / `unchanged`) factually without assuming higher or lower automatically means "better" or "worse."

---

## Quality & Security Snapshot

| Verification Area | Status | Evidence |
|---|---|---|
| **Backend Tests (`pytest` + PostgreSQL 16)** | **170 / 170 passed** | Unit, benchmark, security, extraction, AI waterfall, XAI, timeline & real PG16 integration |
| **Frontend Tests (`node --test`)** | **56 / 56 passed** | Localization parity (`en`/`hi`/`gu`), theme persistence, validation, matching, timeline math |
| **Lint & Production Build** | **0 errors** | ESLint clean + Vite production bundle (~`254 ms`) + 0 dev URLs/keys in `dist/` |
| **GitHub Actions CI/CD** | **Passing** | Runs `pytest` (with `postgres:16-alpine`), `npm test`, `eslint`, `vite build` & Docker image builds |
| **Security & IDOR Isolation** | **Verified** | `scrypt` passwords, `HttpOnly` JWT + DB revocation, `404` on foreign IDs, SQLi/XSS/path-traversal/ZIP-bomb guards |
| **Secret Hygiene** | **Verified** | `0` API keys, `.env`, `.db`, or private files committed in git history |

---

## Quick Start

### Prerequisites
- **Python 3.13+** · **Node.js 22+** · `npm`
- *Optional:* `tesseract` (scanned PDF OCR), `soffice`/LibreOffice (legacy `.doc` on Linux), PostgreSQL 16 (for local PG integration tests)

### 1. Start Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Optional: add free AI provider keys (offline fallback works with zero keys)
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Start Frontend
```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173
```

Visit **`http://127.0.0.1:5173`** — Vite automatically proxies `/api/*` to the FastAPI backend.

### 3. Run All Tests
```bash
# Backend (SQLite + local/service PostgreSQL 16)
cd backend && .venv/bin/python -m pytest -q

# Frontend (unit tests, ESLint, production build)
cd frontend && npm test && npm run lint && npm run build
```

---

## API Reference

<details>
<summary><strong>Click to expand all 21 REST endpoints</strong></summary>

| Group | Method | Endpoint | Auth | Purpose |
|---|---|---|---|---|
| Health | `GET` | `/api/health` | Public | Database liveness probe |
| Health | `GET` | `/api/ready` | Public | Readiness probe (DB + writable private storage) |
| Auth | `POST` | `/api/auth/register` | Public | Register account & issue `HttpOnly` cookie |
| Auth | `POST` | `/api/auth/login` | Public | Sign in & create DB-backed session |
| Auth | `POST` | `/api/auth/logout` | Public | Revoke session & clear cookie |
| Auth | `GET` | `/api/auth/me` | Required | Fetch authenticated user profile |
| Auth | `PATCH` | `/api/auth/profile` | Required | Update name / email |
| Auth | `POST` | `/api/auth/change-password` | Required | Rotate password & revoke prior sessions |
| Auth | `DELETE` | `/api/auth/account` | Required | Permanently delete account, reports & stored files |
| Dashboard | `GET` | `/api/dashboard` | Required | Aggregated metrics, recent reports & activity log |
| Upload | `POST` | `/api/reports/upload` | Required | Upload, validate, extract & store report |
| Reports | `GET` | `/api/reports` | Required | Paginated, searchable, sortable report history |
| Reports | `GET` | `/api/reports/{report_id}` | Required | Full extracted report (user-isolated) |
| Reports | `DELETE` | `/api/reports/{report_id}` | Required | Delete report & private stored file |
| XAI / AI | `GET` | `/api/reports/{report_id}/xai` | Required | Deterministic Layer-1 XAI + cached explanations |
| XAI / AI | `GET` | `/api/reports/{report_id}/explanation` | Required | Cached explanation (`?parameter=&language=`) |
| XAI / AI | `POST` | `/api/reports/{report_id}/explain` | Required | Generate / regenerate validated 3-level explanation |
| Ops | `GET` | `/api/ai/providers/status` | Admin | Provider health & circuit-breaker diagnostics |
| Timeline | `GET` | `/api/reports/timeline/reports` | Required | List reports with date verification status |
| Timeline | `POST` | `/api/reports/timeline/compare` | Required | Compare 2+ reports with compatibility guards |
| Timeline | `POST` | `/api/reports/timeline/explain` | Required | Safety-validated summary of observed changes |

</details>

<details>
<summary><strong>Click to expand Project Structure</strong></summary>

```text
.
├── assets/hermeneus-banner.svg   # Branded README hero banner
├── .github/workflows/ci.yml      # GitHub Actions CI (pytest + PG16, npm test, lint, build, Docker)
├── DEPLOYMENT.md                 # Deployment, backup, PostgreSQL migration & rollback guide
├── docker-compose.yml            # Hardened single-node Compose stack (healthchecks, limits, non-root)
├── render.yaml                   # Free-tier Render Blueprint for FastAPI backend
├── backend/
│   ├── Dockerfile                # Non-root Python 3.13-slim container honoring $PORT
│   ├── pytest.ini                # Pytest pythonpath configuration
│   ├── requirements.txt          # Python dependencies (FastAPI, psycopg, pdfplumber, python-docx, etc.)
│   ├── .env.example              # Safe environment variable template
│   ├── app/
│   │   ├── main.py               # Lifespan, logging, CORS, security headers, /api/health & /api/ready
│   │   ├── core/                 # Config validation, scrypt/JWT security, anti-spoof rate limiter
│   │   ├── db/database.py        # Dual SQLite/PostgreSQL adapter, pooling & advisory-locked migrations
│   │   ├── routes/               # auth, dashboard, upload, reports, explanations, timeline
│   │   ├── schemas/              # Pydantic v2 request/response contracts
│   │   └── services/             # extractors, parser, XAI, 3-level profiles, AI waterfall, validator, storage
│   └── tests/                    # 170 unit, benchmark, security, multiformat & PostgreSQL tests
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

</details>

<details>
<summary><strong>Click to expand Key Environment Variables</strong></summary>

| Variable | Side | Purpose |
|---|---|---|
| `APP_ENV` | Backend | `development` or `production` (enforces `>=32` char secret & secure defaults) |
| `AUTH_SECRET_KEY` | Backend | Signing key for `HttpOnly` HS256 JWT sessions (**required in production**) |
| `DATABASE_URL` | Backend | Unset → local SQLite; `postgresql://...` → pooled PostgreSQL (`DB_POOL_MAX_SIZE=5`) |
| `STORAGE_BACKEND` | Backend | `local` (restricted disk) or `supabase` (private bucket with signed URLs) |
| `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` | Backend | Credentials for private Supabase Storage bucket |
| `FRONTEND_ORIGINS` | Backend | Exact comma-separated allowed CORS origins (never `*` with credentials) |
| `COOKIE_SECURE` / `COOKIE_SAMESITE` | Backend | Use `true` + `none` for cross-origin free-tier hosting (`pages.dev` ↔ `onrender.com`) |
| `VITE_API_BASE_URL` | Frontend | Leave blank behind same-origin Nginx proxy, or set Render backend URL |

See [`backend/.env.example`](backend/.env.example) and [`frontend/.env.example`](frontend/.env.example) for the complete list.

</details>

---

## ₹0/month Free-Tier Deployment

| Layer | Service | Config | Free-Tier Limits |
|---|---|---|---|
| **Frontend** | Cloudflare Pages / Vercel | `frontend/public/_redirects`, `frontend/vercel.json` | Unlimited bandwidth (Cloudflare), auto HTTPS |
| **Backend** | Render Free Web Service | [`render.yaml`](render.yaml) | 512 MB RAM, sleeps after 15 min idle, ephemeral disk |
| **Database** | Supabase Free PostgreSQL | `DATABASE_URL` (`psycopg_pool`, max `5`) | 500 MB DB, pauses after 7 days idle |
| **Storage** | Supabase Private Bucket | `STORAGE_BACKEND=supabase` | 1 GB private storage, signed URLs only |
| **CI/CD** | GitHub Actions | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Automated tests, lint, build & Docker validation |

Full Docker Compose, backup, migration, and rollback steps live in **[`DEPLOYMENT.md`](DEPLOYMENT.md)**.

---

## Known Limitations & Privacy Notice

- **External AI Transmission:** When external providers are enabled, **only extracted parameter names, values, units, reference intervals, flags, and specimen context** are sent over HTTPS — never account emails, passwords, or session cookies.
- **Optional Binaries:** Scanned-only PDF OCR requires `tesseract`; legacy `.doc` conversion on Linux requires LibreOffice (`soffice`).
- **Rate Limiter:** In-memory per process (`--workers 1`); multi-replica scaling requires Redis.
- **Real Patient Data:** Do not upload real patient PHI to third-party free-tier services without completing formal legal, privacy, and compliance review (HIPAA / DPDP / GDPR).

---

<div align="center">

<sub><b>Hermeneus</b> · Built for clarity, grounded in evidence, designed around clinical safety.</sub>

</div>
