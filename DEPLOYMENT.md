# Hermeneus Controlled Deployment & Production Readiness Guide

This document describes what is currently implemented in the repository for controlled single-node deployment and what external infrastructure steps remain before handling real clinical data at multi-instance scale.

## 1. Included Security & Deployment Controls

- **Password Storage**: Memory-hard `scrypt` (`N=16384, r=8, p=1`) with unique 16-byte random salts (`backend/app/core/security.py`).
- **Sessions & Revocation**: Signed HS256 JWT stored in `HttpOnly` cookies (`hermeneus_session`), tracked via SHA-256 `jti` hashes in SQLite `sessions`. Sign-out and password change immediately revoke prior tokens server-side.
- **User Data Isolation**: Every report endpoint (`GET /api/reports`, `GET /api/reports/{id}`, `DELETE /api/reports/{id}`, `GET /api/dashboard`, `GET/POST /api/reports/timeline/*`) filters strictly by authenticated `user_id` and returns `404` for unauthorized IDs.
- **Upload Security**: Supports `.pdf`, `.docx`, `.doc`, `.txt`, `.rtf`, and `.odt` with bounded 10 MB streaming read, magic-byte/signature validation, archive path-traversal rejection, ZIP expansion limit (`50 MB` / `500` entries), and format-specific structure validation before persisting files to `PRIVATE_UPLOAD_DIR/<user_id>/<report_id>.<ext>` (`0700`/`0600` POSIX permissions).
  - *Linux container note*: Legacy `.doc` conversion uses `soffice` (LibreOffice) and scanned-PDF OCR uses `tesseract` + `pytesseract` if installed; otherwise those optional capabilities return explicit non-fabricating warnings/errors.
- **HTTP Hardening**: Adds `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, and `Cache-Control: no-store, private` on `/api/auth`, `/api/reports`, `/api/dashboard`, and `/api/ai`. OpenAPI `/docs` and `/redoc` default to disabled when `APP_ENV=production`.
- **Anti-Spoof Rate Limiting**: `X-Forwarded-For` / `X-Real-IP` headers are ignored unless `TRUST_PROXY_HEADERS=true` is explicitly configured behind a trusted reverse proxy.
- **Health & Readiness**: `GET /api/health` (DB liveness) and `GET /api/ready` (DB + writable `PRIVATE_UPLOAD_DIR`). Nginx exposes `/healthz`.
- **No Sensitive Browser Storage**: Auth tokens and report JSON are never stored in `localStorage`.

## 2. Controlled Single-Node Deployment (Docker Compose)

1. Export a strong secret (minimum 32 characters) and allowed origin(s). Provider keys (`SARVAM_API_KEY`, etc.) and `AI_PROVIDER_PRIORITY` are read from `backend/.env` or injected via environment without baking `.env` files into images:
   ```bash
   export AUTH_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
   export FRONTEND_ORIGINS="https://your-domain.example"
   ```
2. Terminate TLS (HTTPS) in front of port `8080` using Caddy, Traefik, Nginx, or a cloud load balancer so `COOKIE_SECURE=true` cookies transmit over HTTPS.
3. Start services:
   ```bash
   docker compose up --build -d
   ```

## 3. SQLite WAL Backups & Restore Verification

Back up `/app/data/hermeneus.db` using SQLite's online backup API (never copy raw DB files without locking while active):
```bash
python3 -c "import sqlite3; src=sqlite3.connect('/app/data/hermeneus.db'); dst=sqlite3.connect('/backups/hermeneus.db'); src.backup(dst); dst.close(); src.close()"
```
Encrypt backups at rest (e.g., `age` or cloud KMS), back up `/app/data/private_uploads` alongside the DB, apply a documented retention policy (e.g., 30 days encrypted), and test restores into an isolated container monthly.

## 4. External AI Data Transmission Notice

When external AI providers are enabled (`AI_EXPLANATIONS_ENABLED=true`), **extracted laboratory parameter names, numeric values, units, reference intervals, flags, and specimen context** (never user account emails, passwords, or session cookies) are transmitted over HTTPS to the configured provider (`Sarvam AI`, `Gemini`, `Groq`, `OpenRouter`, `Cerebras`, or `Hugging Face`) solely to generate educational explanations. If all external providers are disabled or unavailable, Hermeneus serves deterministic local explanations with zero external transmission.

## 5. PostgreSQL Migration & Rollback (Free Supabase / Production)

Hermeneus supports both **SQLite** (default when `DATABASE_URL` is unset) and **PostgreSQL** (`DATABASE_URL=postgresql://...` via `psycopg` + `psycopg-pool` with conservative pool limits `DB_POOL_MIN_SIZE=1`, `DB_POOL_MAX_SIZE=5`).

### Migration Procedure
1. Create a Supabase project and obtain the PostgreSQL connection string (`?sslmode=require`).
2. Set `DATABASE_URL` and `STORAGE_BACKEND=supabase` in Render's environment variables.
3. On startup, `run_migrations()` acquires PostgreSQL advisory lock `73829104` and applies versioned schema migrations (`1`, `2`, `3`) into `schema_migrations`.
4. **Never delete existing SQLite data**: keep a local SQLite backup (`hermeneus.db`) before switching `DATABASE_URL` in production.

### Rollback Procedure
1. Unset or remove `DATABASE_URL` (or point back to the preserved SQLite volume) and redeploy the previous release.
2. For PostgreSQL schema rollback in an emergency, restore from Supabase's pre-deploy backup/dump taken via `pg_dump --format=custom` before applying new migrations.

## 6. Remaining Infrastructure Steps for Multi-Instance / Regulated Production

1. **In-Memory Rate Limiter → Redis**: `backend/app/core/rate_limit.py` stores sliding windows per process memory; distributed multi-replica deployments require Redis-backed counters.
2. **TLS Termination, DNS & Secrets Management**: Production domains require A/AAAA/CNAME DNS records, valid HTTPS certificates (provider-managed or ACM/Let's Encrypt) with HTTP→HTTPS redirect, and secret injection rather than `.env` files on disk.
3. **Encryption at Rest, Log Shipping & Compliance**: Encrypted block storage, centralized SIEM log forwarding (excluding PHI/tokens), and formal legal/regulatory review (HIPAA/DPDP/GDPR) are host/organizational responsibilities.
