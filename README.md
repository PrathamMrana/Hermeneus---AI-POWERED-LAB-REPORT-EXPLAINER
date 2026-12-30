<div align="center">

<img src="assets/hermeneus-banner.svg" alt="Hermeneus — AI-Powered Multilingual Medical Report Explainer" width="100%" />

<br />

[![CI/CD](https://img.shields.io/github/actions/workflow/status/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI%2FCD)](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/actions/workflows/ci.yml)
![FastAPI](https://img.shields.io/badge/FastAPI-Python%203.13-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React%2019-Vite%208%20%7C%20Tailwind%204-2563EB?style=for-the-badge&logo=react&logoColor=white)
![Database](https://img.shields.io/badge/SQLite%20%7C%20PostgreSQL%2016-Dual%20Engine-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-246%20Passing-16A34A?style=for-the-badge&logo=pytest&logoColor=white)
![Cost](https://img.shields.io/badge/Staging-%E2%82%B90%2Fmonth%20Free%20Tier-0F766E?style=for-the-badge)

<br />

[![Repository](https://img.shields.io/badge/GitHub-Repository-181717?style=flat-square&logo=github)](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER)
[![Actions](https://img.shields.io/badge/Actions-CI%2FCD%20Runs-2088FF?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/actions)
[![Issues](https://img.shields.io/badge/Issues-Report%20a%20Bug-D73A49?style=flat-square&logo=github)](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/issues)
[![Pull Requests](https://img.shields.io/badge/PRs-Contribute-2EA44F?style=flat-square&logo=github)](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/pulls)
[![Sample Report](https://img.shields.io/badge/Sample-DOCX%20Lab%20Report-2B579A?style=flat-square&logo=microsoftword&logoColor=white)](sample-data/sample_lab_report.docx)

<br />

**[✨ Why Hermeneus](#-why-hermeneus-stands-out)** ·
**[🏗️ Architecture](#%EF%B8%8F-system-architecture)** ·
**[🧠 3-Level XAI](#-3-level-progressive-explanation-engine)** ·
**[🛡️ AI Waterfall](#%EF%B8%8F-7-layer-ai-waterfall--safety-gate)** ·
**[📈 Timeline](#-health-timeline--longitudinal-comparison)** ·
**[🚀 Quick Start](#-quick-start)** ·
**[📡 API](#-api-reference)** ·
**[🔄 CI/CD](#-cicd--deployment)**

<br />

<table>
<tr>
<td align="center" width="16%"><h3>📄 9</h3><sub>Accepted Formats<br />(6 Docs + 3 Images*)</sub></td>
<td align="center" width="16%"><h3>🔬 40+</h3><sub>Analyte Profiles</sub></td>
<td align="center" width="16%"><h3>🌐 3</h3><sub>Native Languages</sub></td>
<td align="center" width="16%"><h3>🤖 7</h3><sub>AI Fallback Layers</sub></td>
<td align="center" width="16%"><h3>✅ 246</h3><sub>Automated Tests</sub></td>
<td align="center" width="16%"><h3>🔒 ₹0</h3><sub>Free Staging Stack</sub></td>
</tr>
</table>

> **⚕️ Medical Disclaimer:** Hermeneus is an **educational platform only**. It does **not** diagnose conditions, prescribe medications, recommend dosages, or replace a qualified healthcare clinician.
>
> **\*Image Uploads:** `.jpg`, `.jpeg`, and `.png` images are accepted and securely validated (extension, MIME, magic bytes, Pillow decode & 40 MP decompression guard). **OCR extraction is not enabled yet** and returns a clear warning with `0` extracted parameters.

</div>

---

## ✨ Why Hermeneus Stands Out

Most "AI lab explainers" paste raw report text into a single LLM prompt and hope for accuracy. **Hermeneus is built as a deterministic clinical-data engine first — and a validated multilingual AI explainer second.**

| Dimension | ❌ Generic LLM Wrapper | ✅ Hermeneus |
|---|---|---|
| **📄 Upload & Extraction** | Dumps raw text into prompts | Unified IR across **6 document formats** (`PDF`, `DOCX`, `DOC`, `TXT`, `RTF`, `ODT`) + validated **3 image formats** (`JPG`, `JPEG`, `PNG`, no OCR yet) |
| **📐 Range Math** | Lets the LLM guess numbers | Exact **`Decimal` calculations** for bounded (`13.0–17.0`) and one-sided (`<130`, `>=40`) intervals |
| **🛡️ Hallucination Control** | Unchecked AI prose | **Strict validator** blocks invented values, altered units/flags, wrong scripts & diagnostic claims |
| **🧠 Explanation Depth** | Generic definitions | **3 progressive levels** anchored to your exact value, unit decoder & same-report sibling panels |
| **⚡ Reliability** | Breaks on `429` / `503` | **7-layer waterfall** with `HTTP 413` adaptive chunk halving + instant offline 3-level fallback |
| **🌐 Languages** | English-only or mixed text | **English · हिन्दी · ગુજરાતી** with strict requested-script verification |
| **📈 Trends** | Blind name matching | Compatibility engine guarding units, specimens, methodologies & zero-baseline percentages |
| **🔐 Privacy & Storage** | Public buckets / weak auth | `scrypt` + `HttpOnly` JWT + DB sessions + strict `user_id` scoping + private signed URLs |

---

## 🎯 Feature Showcase

<table>
<tr>
<td width="50%" valign="top">

### 📄 Multi-Format Extraction & Image Validation
- **6 document formats:** `.pdf`, `.docx`, `.doc`, `.txt`, `.rtf`, `.odt`
- **3 image formats (validated, no OCR yet):** `.jpg`, `.jpeg`, `.png` with magic-byte checks, Pillow `verify()` + full pixel `load()`, and `40 MP` decompression-bomb guard
- **TXT Pipe Tables:** Reconstructs empty trailing columns (`INR | 1.1 | | 0.8-1.2 |`), Markdown separators, header synonyms, soft-wrapped rows & mixed prose
- **Security Guards:** MIME + signature checks, ZIP-bomb limit (`50 MB / 500 entries`), path-traversal protection & `10 MB` streaming cap
- **Honest Non-Fabrication:** Scanned-only PDFs return `scanned_pdf_no_ocr`; uploaded images return `0` parameters with an explicit OCR-pending warning

</td>
<td width="50%" valign="top">

### 🧠 3-Level Progressive XAI Engine
- **40+ curated profiles:** CBC & differentials, biochemistry, liver/renal panels, lipids, thyroid, iron studies, vitamins, coagulation (`PT`, `INR`, `aPTT`, `D-Dimer`, `Fibrinogen`), inflammation (`CRP`, `ESR`), and urinalysis
- **Native multilingual prose:** English (`en`), Hindi (`hi`), Gujarati (`gu`)
- **Zero filler:** Explains *what it is, what the unit means, exact distance from bounds, related same-report results, biological mechanism,* and *clinical limits*

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📈 Health Timeline & Comparison
- Compares 2+ reports chronologically using **verified clinical/report dates**
- Enforces **unit, specimen & methodology compatibility** before plotting
- Safe `Decimal` deltas + undefined zero-baseline protection
- Interactive SVG trend charts with localized tooltips & **8-category non-comparable diagnostics**

</td>
<td width="50%" valign="top">

### 🏗️ Cloud-Ready Architecture
- **Dual DB engine:** SQLite WAL (local/dev) & **PostgreSQL 16** (`psycopg` + `psycopg-pool`, advisory-locked migrations)
- **Private storage:** Restricted local disk (`0700`/`0600`) or **Supabase Private Bucket** (`STORAGE_BACKEND=supabase`) with short-lived signed URLs (`30–600s`)
- **Polished UI:** Intentional Light/Dark Mode, verified down to **`346 × 800`** mobile with zero horizontal overflow

</td>
</tr>
</table>

---

## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend · React 19 + Vite 8 + Tailwind 4"]
        UI["Landing · Auth · Dashboard · Upload · Results · History · Timeline · Settings"]
        STATE["i18n (EN / HI / GU) · Theme (Light / Dark) · Dedup API Client"]
    end

    subgraph Edge["Proxy / TLS Layer"]
        NGX["Nginx (unprivileged) / Vercel / Cloudflare Pages"]
    end

    subgraph Backend["Backend · FastAPI + Uvicorn (Python 3.13)"]
        AUTH["Auth & Session Revocation\nscrypt · HS256 JWT · HttpOnly Cookie"]
        EXT["Multi-Format Extractor & Validator\nPDF · DOCX · DOC · TXT · RTF · ODT · JPG/JPEG/PNG*"]
        XAI["Deterministic XAI Engine\nDecimal Math · Panel Synthesis"]
        VAL["Safety & Anti-Hallucination Gate\nNumeric · Script · Specimen · Injection"]
        TIME["Health Timeline Engine\nCompatibility Matrix · Delta Math"]
    end

    subgraph AI["7-Layer Explanation Waterfall"]
        P["Sarvam → Gemini → Groq → OpenRouter → Cerebras → Hugging Face"]
        FB["LocalDeterministicProvider\n(All 3 Levels Offline)"]
    end

    subgraph Store["Private Persistence"]
        DB[("SQLite (WAL) / PostgreSQL 16\nAdvisory-Locked Migrations")]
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

## 🔄 End-to-End Request Pipeline

```mermaid
sequenceDiagram
    participant U as User Browser
    participant API as FastAPI Backend
    participant EXT as Extractor & Validator
    participant XAI as Deterministic XAI
    participant AI as AI Waterfall
    participant VAL as Safety Validator
    participant DB as SQLite / PostgreSQL

    U->>API: POST /api/reports/upload (PDF/DOCX/DOC/TXT/RTF/ODT/JPG/JPEG/PNG)
    API->>EXT: Extension + MIME + magic-byte / Pillow / ZIP checks
    EXT-->>API: Structured IR (or validated image notice, no OCR yet)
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

## 🧠 3-Level Progressive Explanation Engine

Anchored to a real extracted measurement (**`Hemoglobin = 13.4 g/dL`**, printed range **`13.0–17.0 g/dL`**):

| Level | Audience | What Hermeneus Shows |
|---|---|---|
| **🟢 Level 1 · ELI5** | Zero medical background | *"Think of hemoglobin as tiny red delivery trucks packed inside your red blood cells. Made in your bone marrow with iron, they carry oxygen from your lungs to your brain, muscles, and heart."* |
| **🔵 Level 2 · Your Report** | Reading your exact number | *"Your actual result is **`13.4 g/dL`** against **`13.0–17.0 g/dL`** — **`0.4 g/dL` above the lower limit (`13.0`)** and **`3.6 g/dL` below the upper limit (`17.0`)**. Same-report peers: `RBC`, `PCV`, `MCV`, `MCH`."* |
| **🟣 Level 3 · Deep Science** | Deeper understanding | *Oxygen-binding physiology, bone-marrow synthesis, mechanisms behind low/high values, influencing factors, verified sources & clinical limitations of a single reading.* |

> **📏 Built-in Unit Decoder:** Translates `g/dL`, `mg/dL`, `mg/L`, `U/L`, `mmol/L`, `mEq/L`, `µmol/L`, `ng/mL`, `pg/mL`, `µg/dL`, `mm/hr`, `sec`, `mOsm/kg`, `fL`, `10^3/µL`, `/HPF`, and `%` into everyday language.

---

## 🛡️ 7-Layer AI Waterfall & Safety Gate

```text
1. Sarvam AI  →  2. Gemini  →  3. Groq  →  4. OpenRouter  →  5. Cerebras  →  6. Hugging Face  →  7. LocalDeterministicProvider
```

- **🎯 Smart Error Classification:** Separates transient `429` rate limits (bounded backoff + `Retry-After`) from permanent `429` quota exhaustion (no wasted retries, triggers cooldown), `401/403` auth errors, `402` tier limits, `5xx`, timeouts, and malformed JSON.
- **🧩 Adaptive `HTTP 413` Splitting:** Recursively halves oversized parameter batches on `413` and advances to the next provider when a single analyte exceeds payload limits.
- **🏷️ Honest Attribution:** Badges clearly distinguish **Newly generated (live AI)**, **Cached**, and **Evidence-based local explanation (deterministic fallback)**.
- **🧱 Prompt-Injection Defense:** Uploaded report text is treated strictly as untrusted data — embedded instructions cannot overwrite extracted values, leak keys, or trigger diagnostic phrasing.

---

## 📈 Health Timeline & Longitudinal Comparison

- **📅 Verified Date Ordering:** Uses laboratory/report dates — missing or ambiguous dates are flagged explicitly rather than silently replaced with upload timestamps.
- **🚫 8 Non-Comparable Categories:** Single observation · Incompatible units · Different specimen types · Different methodologies · Qualitative results · Missing/ambiguous dates · Missing/invalid values · Duplicate conflicts.
- **⚖️ Clinical Neutrality:** Reports `increased` / `decreased` / `unchanged` factually without assuming a higher or lower value automatically means "better" or "worse."

---

## ✅ Quality & Security Snapshot

| Verification Area | Status | Evidence |
|---|---|---|
| **🧪 Backend Tests (`pytest` + PG 16)** | **189 / 189 passed** | Unit, benchmark, image validation, security, extraction, AI waterfall, XAI, timeline & real PG16 integration |
| **🎨 Frontend Tests (`node --test`)** | **57 / 57 passed** | File validation (incl. images), localization parity (`en`/`hi`/`gu`), theme, matching & timeline math |
| **🧹 Lint & Production Build** | **0 errors** | ESLint clean + Vite production bundle (~`244 ms`) |
| **⚙️ GitHub Actions CI/CD** | **Configured** | Runs `pytest` (`postgres:16-alpine`), `npm test`, `eslint`, `vite build`, Docker builds & optional Render deploy hook |
| **🔐 Security & IDOR Isolation** | **Verified** | `scrypt`, `HttpOnly` JWT + DB revocation, `404` on foreign IDs, SQLi/XSS/ZIP-bomb/image-bomb guards |
| **🙈 Secret Hygiene** | **Verified** | `0` API keys, `.env`, `.db`, or private files committed in git history |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.13+** · **Node.js 22+** · `npm`
- *Optional:* `tesseract` (scanned PDF OCR), `soffice` / LibreOffice (legacy `.doc` on Linux), PostgreSQL 16 (local PG integration tests)

### 1️⃣ Clone & Start Backend
```bash
git clone https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER.git
cd Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Optional: add free AI provider keys (offline fallback works with zero keys)
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2️⃣ Start Frontend
```bash
cd ../frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173
```

Open **`http://127.0.0.1:5173`** — Vite automatically proxies `/api/*` to the FastAPI backend. Try uploading the included synthetic report: [`sample-data/sample_lab_report.docx`](sample-data/sample_lab_report.docx).

### 3️⃣ Run All Tests
```bash
# Backend (SQLite + local/service PostgreSQL 16)
cd backend && .venv/bin/python -m pytest -v --tb=short

# Frontend (unit tests, ESLint, production build)
cd frontend && npm test && npm run lint && npm run build
```

See also: [`backend/README.md`](backend/README.md) · [`frontend/README.md`](frontend/README.md)

---

## 📡 API Reference

<details>
<summary><strong>🔽 Click to expand all 21 REST endpoints</strong></summary>

| Group | Method | Endpoint | Auth | Purpose |
|---|---|---|---|---|
| 🩺 Health | `GET` | `/api/health` | Public | Database liveness probe |
| 🩺 Health | `GET` | `/api/ready` | Public | Readiness probe (DB + writable private storage) |
| 🔐 Auth | `POST` | `/api/auth/register` | Public | Register account & issue `HttpOnly` cookie |
| 🔐 Auth | `POST` | `/api/auth/login` | Public | Sign in & create DB-backed session |
| 🔐 Auth | `POST` | `/api/auth/logout` | Public | Revoke session & clear cookie |
| 🔐 Auth | `GET` | `/api/auth/me` | Required | Fetch authenticated user profile |
| 🔐 Auth | `PATCH` | `/api/auth/profile` | Required | Update name / email |
| 🔐 Auth | `POST` | `/api/auth/change-password` | Required | Rotate password & revoke prior sessions |
| 🔐 Auth | `DELETE` | `/api/auth/account` | Required | Permanently delete account, reports & stored files |
| 📊 Dashboard | `GET` | `/api/dashboard` | Required | Aggregated metrics, recent reports & activity log |
| 📤 Upload | `POST` | `/api/reports/upload` | Required | Upload, validate, extract (docs) or validate (images) & store |
| 🗂️ Reports | `GET` | `/api/reports` | Required | Paginated, searchable, sortable report history |
| 🗂️ Reports | `GET` | `/api/reports/{report_id}` | Required | Full extracted report (user-isolated) |
| 🗂️ Reports | `DELETE` | `/api/reports/{report_id}` | Required | Delete report & private stored file |
| 🧠 XAI / AI | `GET` | `/api/reports/{report_id}/xai` | Required | Deterministic Layer-1 XAI + cached explanations |
| 🧠 XAI / AI | `GET` | `/api/reports/{report_id}/explanation` | Required | Cached explanation (`?parameter=&language=`) |
| 🧠 XAI / AI | `POST` | `/api/reports/{report_id}/explain` | Required | Generate / regenerate validated 3-level explanation |
| 🧰 Ops | `GET` | `/api/ai/providers/status` | Admin | Provider health & circuit-breaker diagnostics |
| 📈 Timeline | `GET` | `/api/reports/timeline/reports` | Required | List reports with date verification status |
| 📈 Timeline | `POST` | `/api/reports/timeline/compare` | Required | Compare 2+ reports with compatibility guards |
| 📈 Timeline | `POST` | `/api/reports/timeline/explain` | Required | Safety-validated summary of observed changes |

</details>

<details>
<summary><strong>📁 Click to expand Project Structure</strong></summary>

```text
.
├── assets/hermeneus-banner.svg   # Branded README hero banner
├── sample-data/                  # Synthetic sample DOCX lab report
├── .github/workflows/ci.yml      # GitHub Actions CI/CD (pytest + PG16, npm test, lint, build, Docker, optional Render hook)
├── DEPLOYMENT.md                 # Deployment, backup, PostgreSQL migration & rollback guide
├── docker-compose.yml            # Hardened single-node Compose stack (healthchecks, limits, non-root)
├── render.yaml                   # Free-tier Render Blueprint for FastAPI backend
├── backend/
│   ├── Dockerfile                # Non-root Python 3.13-slim container honoring $PORT
│   ├── pytest.ini                # Pytest pythonpath configuration
│   ├── requirements.txt          # Python dependencies (FastAPI, psycopg, pdfplumber, python-docx, Pillow, etc.)
│   ├── .env.example              # Safe environment variable template
│   ├── app/
│   │   ├── main.py               # Lifespan, logging, CORS, security headers, /api/health & /api/ready
│   │   ├── core/                 # Config validation, scrypt/JWT security, anti-spoof rate limiter
│   │   ├── db/database.py        # Dual SQLite/PostgreSQL adapter, pooling & advisory-locked migrations
│   │   ├── routes/               # auth, dashboard, upload, reports, explanations, timeline
│   │   ├── schemas/              # Pydantic v2 request/response contracts
│   │   └── services/             # extractors, parser, XAI, 3-level profiles, AI waterfall, validator, storage
│   └── tests/                    # 189 unit, image validation, benchmark, security, multiformat & PG tests
└── frontend/
    ├── Dockerfile                # Multi-stage non-root nginx-unprivileged container
    ├── nginx.conf                # Gzip, immutable /assets caching, /healthz, SPA fallback & /api proxy
    ├── vercel.json               # Vercel SPA rewrite rules
    ├── public/_redirects         # Cloudflare Pages SPA fallback rules
    ├── .env.example              # Optional VITE_API_BASE_URL template
    └── src/
        ├── pages/                # Landing, Auth, Dashboard, Upload, Results, History, Timeline, Settings
        ├── components/           # DropzoneUploader, ExplanationPanel, TimelineTrendChart, Navbar, etc.
        └── utils/                # API client, file validation, unit formatting, i18n (en/hi/gu), theme
```

</details>

<details>
<summary><strong>🔑 Click to expand Key Environment Variables</strong></summary>

| Variable | Side | Purpose |
|---|---|---|
| `APP_ENV` | Backend | `development` or `production` (enforces `>=32` char secret & secure defaults) |
| `AUTH_SECRET_KEY` | Backend | Signing key for `HttpOnly` HS256 JWT sessions (**required in production**) |
| `DATABASE_URL` | Backend | Unset → local SQLite; `postgresql://...` → pooled PostgreSQL (`DB_POOL_MAX_SIZE=5`) |
| `STORAGE_BACKEND` | Backend | `local` (restricted disk) or `supabase` (private bucket with signed URLs) |
| `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` | Backend | Credentials for private Supabase Storage bucket |
| `FRONTEND_ORIGINS` | Backend | Exact comma-separated allowed CORS origins (never `*` with credentials) |
| `COOKIE_SECURE` / `COOKIE_SAMESITE` | Backend | Use `true` + `none` for cross-origin free-tier hosting (`vercel.app` ↔ `onrender.com`) |
| `VITE_API_BASE_URL` | Frontend | Leave blank behind same-origin Nginx proxy, or set Render backend URL |

See [`backend/.env.example`](backend/.env.example) and [`frontend/.env.example`](frontend/.env.example) for the complete list.

</details>

---

## 🔄 CI/CD & Deployment

| Layer | Service | Config | Strategy |
|---|---|---|---|
| **🔄 CI** | GitHub Actions | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Parallel `backend-test` (Python 3.13 + `postgres:16-alpine`) & `frontend-test` (Node 22), then `docker-build`; concurrency cancels stale PR runs |
| **🌐 Frontend** | Vercel / Cloudflare Pages | [`frontend/vercel.json`](frontend/vercel.json), [`frontend/public/_redirects`](frontend/public/_redirects) | Root Directory `frontend`; production deploys from `main`, PRs get preview deployments |
| **⚙️ Backend** | Render Free Web Service | [`render.yaml`](render.yaml) | Recommended: Auto-Deploy **After CI Checks Pass** (zero secrets, no duplicate deploys). Opt-in hook mode: set `RENDER_DEPLOY_MODE=hook` + `RENDER_DEPLOY_HOOK_URL` secret |
| **🗄️ Database** | Supabase Free PostgreSQL | `DATABASE_URL` (`psycopg_pool`, max `5`) | 500 MB DB, advisory-locked migrations, pauses after 7 days idle |
| **🔒 Storage** | Supabase Private Bucket | `STORAGE_BACKEND=supabase` | 1 GB private storage, signed URLs only (`30–600s`) |
| **🐳 Self-Host** | Docker Compose | [`docker-compose.yml`](docker-compose.yml) | Non-root containers, healthchecks & Nginx `/api` proxy |

📘 Full Docker Compose, backup, migration, and rollback steps live in **[`DEPLOYMENT.md`](DEPLOYMENT.md)**.

---

## ⚠️ Known Limitations & Privacy Notice

- **🖼️ Image OCR Pending:** `.jpg`, `.jpeg`, and `.png` images are securely validated and stored privately, with OCR text extraction planned as the next milestone.
- **🔒 External AI Transmission:** When external providers are enabled, **only extracted parameter names, values, units, reference intervals, flags, and specimen context** are sent over HTTPS — never account emails, passwords, or session cookies.
- **🧩 Optional Binaries:** Scanned-only PDF OCR requires `tesseract`; legacy `.doc` conversion on Linux requires LibreOffice (`soffice`).
- **⏱️ Rate Limiter:** In-memory per process (`--workers 1`); multi-replica scaling requires Redis.
- **🏛️ Real Patient Data:** Do not upload real patient PHI to third-party free-tier services without formal legal, privacy, and compliance review (HIPAA / DPDP / GDPR).

---

<div align="center">

<sub><b>Hermeneus</b> · Built for clarity, grounded in evidence, designed around clinical safety. ✨</sub>

<br /><br />

[GitHub Repo](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER) ·
[CI/CD Pipeline](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/actions/workflows/ci.yml) ·
[Report Issue](https://github.com/PrathamMrana/Hermeneus---AI-POWERED-LAB-REPORT-EXPLAINER/issues) ·
[Deployment Guide](DEPLOYMENT.md) ·
[Sample Lab Report](sample-data/sample_lab_report.docx)

</div>
