"""Application configuration loaded from environment variables with safe defaults."""

import os
from pathlib import Path
import secrets


def _load_dotenv_file(env_path: Path) -> None:
    """Load simple KEY=VALUE lines from `backend/.env` without overriding OS env."""
    if not env_path.is_file():
        return
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            clean_key = key.strip()
            clean_val = value.strip()
            if len(clean_val) >= 2 and (
                (clean_val[0] == clean_val[-1] == '"')
                or (clean_val[0] == clean_val[-1] == "'")
            ):
                clean_val = clean_val[1:-1]
            if clean_key and clean_key not in os.environ:
                os.environ[clean_key] = clean_val
    except OSError:
        pass


def _parse_csv(raw_value: str | None, default: list[str] | None = None) -> list[str]:
    if not raw_value:
        return list(default) if default is not None else []
    return [item.strip() for item in raw_value.split(",") if item.strip()]


def _parse_origins(raw_value: str | None) -> list[str]:
    return _parse_csv(
        raw_value,
        default=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:5174",
        ],
    )


def _parse_bool(raw_value: str | None, default: bool = False) -> bool:
    if raw_value is None:
        return default
    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


BACKEND_ROOT = Path(__file__).resolve().parents[2]
_load_dotenv_file(BACKEND_ROOT / ".env")
DATA_DIR = Path(os.getenv("HERMENEUS_DATA_DIR", str(BACKEND_ROOT / "data"))).resolve()
DB_PATH = Path(os.getenv("HERMENEUS_DB_PATH", str(DATA_DIR / "hermeneus.db"))).resolve()
DATABASE_URL = (os.getenv("DATABASE_URL") or "").strip()
DB_POOL_MIN_SIZE = max(1, int(os.getenv("DB_POOL_MIN_SIZE", "1")))
DB_POOL_MAX_SIZE = max(DB_POOL_MIN_SIZE, min(20, int(os.getenv("DB_POOL_MAX_SIZE", "5"))))
PRIVATE_UPLOAD_DIR = Path(
    os.getenv("PRIVATE_UPLOAD_DIR", str(DATA_DIR / "private_uploads"))
).resolve()
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local").strip().lower()
SUPABASE_URL = (os.getenv("SUPABASE_URL") or "").strip().rstrip("/")
SUPABASE_SERVICE_ROLE_KEY = (os.getenv("SUPABASE_SERVICE_ROLE_KEY") or "").strip()
SUPABASE_STORAGE_BUCKET = (os.getenv("SUPABASE_STORAGE_BUCKET") or "hermeneus-private-reports").strip()


def _load_or_create_secret_key() -> str:
    env_key = os.getenv("AUTH_SECRET_KEY")
    if env_key and len(env_key.strip()) >= 32:
        return env_key.strip()
    if os.getenv("APP_ENV", "development").strip().lower() == "production":
        raise RuntimeError(
            "AUTH_SECRET_KEY (>= 32 chars) must be set via environment variable in production."
        )
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(DATA_DIR, 0o700)
    secret_file = DATA_DIR / ".dev_session_secret"
    if secret_file.exists():
        stored = secret_file.read_text(encoding="utf-8").strip()
        if len(stored) >= 32:
            return stored
    generated = secrets.token_urlsafe(48)
    secret_file.write_text(generated, encoding="utf-8")
    os.chmod(secret_file, 0o600)
    return generated


APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
APP_TITLE = "Hermeneus Backend API"
APP_VERSION = "0.3.0"
APP_DESCRIPTION = (
    "Authenticated multi-format laboratory report extraction, user-isolated storage, "
    "and parameter structuring API for Hermeneus. Educational use only."
)

MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_MB = int(os.getenv("MAX_DOCX_UNCOMPRESSED_MB", "50"))
MAX_DOCX_UNCOMPRESSED_BYTES = MAX_DOCX_UNCOMPRESSED_MB * 1024 * 1024
MAX_DOCX_ARCHIVE_ENTRIES = int(os.getenv("MAX_DOCX_ARCHIVE_ENTRIES", "500"))
MAX_PDF_PAGES = max(1, int(os.getenv("MAX_PDF_PAGES", "50")))
DOCUMENT_PROCESSING_TIMEOUT_SECONDS = max(
    5.0, float(os.getenv("DOCUMENT_PROCESSING_TIMEOUT_SECONDS", "30.0"))
)
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt", ".rtf", ".odt", ".jpg", ".jpeg", ".png"}
FRONTEND_ORIGINS = _parse_origins(os.getenv("FRONTEND_ORIGINS"))

AUTH_SECRET_KEY = _load_or_create_secret_key()
SESSION_COOKIE_NAME = os.getenv("SESSION_COOKIE_NAME", "hermeneus_session")
SESSION_TTL_HOURS = int(os.getenv("SESSION_TTL_HOURS", "24"))
COOKIE_SECURE = _parse_bool(os.getenv("COOKIE_SECURE"), default=(APP_ENV == "production"))
_RAW_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax").strip().lower()
if _RAW_SAMESITE not in {"lax", "strict", "none"}:
    raise RuntimeError("COOKIE_SAMESITE must be one of: lax, strict, none.")
if _RAW_SAMESITE == "none" and not COOKIE_SECURE:
    raise RuntimeError("COOKIE_SAMESITE=none requires COOKIE_SECURE=true.")
COOKIE_SAMESITE = _RAW_SAMESITE

if APP_ENV == "production" and "*" in FRONTEND_ORIGINS:
    raise RuntimeError("FRONTEND_ORIGINS cannot contain '*' when credentials are enabled.")

EXPOSE_API_DOCS = _parse_bool(
    os.getenv("EXPOSE_API_DOCS"),
    default=(APP_ENV != "production"),
)
TRUST_PROXY_HEADERS = _parse_bool(os.getenv("TRUST_PROXY_HEADERS"), default=False)

RATE_LIMIT_ENABLED = _parse_bool(os.getenv("RATE_LIMIT_ENABLED"), default=True)
AUTH_RATE_LIMIT_PER_MIN = int(os.getenv("AUTH_RATE_LIMIT_PER_MIN", "30"))
UPLOAD_RATE_LIMIT_PER_MIN = int(os.getenv("UPLOAD_RATE_LIMIT_PER_MIN", "40"))
AI_RATE_LIMIT_PER_MIN = int(os.getenv("AI_RATE_LIMIT_PER_MIN", "25"))

ADMIN_EMAILS = {item.lower() for item in _parse_csv(os.getenv("ADMIN_EMAILS"))}
ADMIN_STATUS_KEY = (os.getenv("ADMIN_STATUS_KEY") or "").strip()

# AI Explanation & Multi-Provider Fallback Configuration
AI_EXPLANATIONS_ENABLED = _parse_bool(os.getenv("AI_EXPLANATIONS_ENABLED"), default=True)
AI_EXPLANATION_VERSION = os.getenv("AI_EXPLANATION_VERSION", "v7").strip() or "v7"
AI_PROVIDER_PRIORITY = [
    p.lower()
    for p in _parse_csv(
        os.getenv("AI_PROVIDER_PRIORITY"),
        default=[
            "sarvam",
            "gemini",
            "groq",
            "openrouter",
            "cerebras",
            "huggingface",
            "local",
        ],
    )
]
DISABLED_AI_PROVIDERS = {
    p.lower() for p in _parse_csv(os.getenv("DISABLED_AI_PROVIDERS"))
}
AI_REQUEST_TIMEOUT_SECONDS = float(os.getenv("AI_REQUEST_TIMEOUT_SECONDS", "12.0"))
AI_MAX_RETRIES = max(0, min(3, int(os.getenv("AI_MAX_RETRIES", "1"))))
AI_RETRY_BACKOFF_SECONDS = float(os.getenv("AI_RETRY_BACKOFF_SECONDS", "0.6"))
AI_CIRCUIT_BREAKER_THRESHOLD = max(
    1, int(os.getenv("AI_CIRCUIT_BREAKER_THRESHOLD", "3"))
)
AI_CIRCUIT_BREAKER_COOLDOWN_SECONDS = float(
    os.getenv("AI_CIRCUIT_BREAKER_COOLDOWN_SECONDS", "120.0")
)
AI_MAX_PARAMETERS_PER_CALL = max(
    5, int(os.getenv("AI_MAX_PARAMETERS_PER_CALL", "12"))
)

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or "").strip()
GEMINI_MODEL = (os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip()
GEMINI_BASE_URL = (
    os.getenv("GEMINI_BASE_URL") or "https://generativelanguage.googleapis.com/v1beta"
).rstrip("/")
GEMINI_ENABLED = _parse_bool(os.getenv("GEMINI_ENABLED"), default=True)

GROQ_API_KEY = (os.getenv("GROQ_API_KEY") or "").strip()
GROQ_MODEL = (os.getenv("GROQ_MODEL") or "openai/gpt-oss-120b").strip()
GROQ_BASE_URL = (os.getenv("GROQ_BASE_URL") or "https://api.groq.com/openai/v1").rstrip("/")
GROQ_ENABLED = _parse_bool(os.getenv("GROQ_ENABLED"), default=True)

CEREBRAS_API_KEY = (os.getenv("CEREBRAS_API_KEY") or "").strip()
CEREBRAS_MODEL = (os.getenv("CEREBRAS_MODEL") or "gpt-oss-120b").strip()
CEREBRAS_BASE_URL = (
    os.getenv("CEREBRAS_BASE_URL") or "https://api.cerebras.ai/v1"
).rstrip("/")
CEREBRAS_ENABLED = _parse_bool(os.getenv("CEREBRAS_ENABLED"), default=True)

OPENROUTER_API_KEY = (os.getenv("OPENROUTER_API_KEY") or "").strip()
OPENROUTER_MODEL = (os.getenv("OPENROUTER_MODEL") or "openrouter/free").strip()
OPENROUTER_BASE_URL = (
    os.getenv("OPENROUTER_BASE_URL") or "https://openrouter.ai/api/v1"
).rstrip("/")
OPENROUTER_ENABLED = _parse_bool(os.getenv("OPENROUTER_ENABLED"), default=True)
SARVAM_API_KEY = (os.getenv("SARVAM_API_KEY") or "").strip()
SARVAM_MODEL = (os.getenv("SARVAM_MODEL") or "sarvam-105b").strip()
SARVAM_BASE_URL = (
    os.getenv("SARVAM_BASE_URL") or "https://api.sarvam.ai"
).rstrip("/")
SARVAM_ENABLED = _parse_bool(os.getenv("SARVAM_ENABLED"), default=True)

HUGGINGFACE_API_KEY = (os.getenv("HUGGINGFACE_API_KEY") or "").strip()
HUGGINGFACE_MODEL = (
    os.getenv("HUGGINGFACE_MODEL") or "meta-llama/Llama-3.1-8B-Instruct"
).strip()
HUGGINGFACE_BASE_URL = (
    os.getenv("HUGGINGFACE_BASE_URL") or "https://router.huggingface.co/v1"
).rstrip("/")
HUGGINGFACE_ENABLED = _parse_bool(os.getenv("HUGGINGFACE_ENABLED"), default=True)

LOCAL_FALLBACK_ENABLED = _parse_bool(os.getenv("LOCAL_FALLBACK_ENABLED"), default=True)
