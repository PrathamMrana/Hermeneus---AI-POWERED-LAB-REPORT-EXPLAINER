"""Pytest session configuration isolating SQLite DB and private upload storage in temp dir."""

import os
from pathlib import Path
import shutil
import tempfile
import uuid

_TEST_DATA_ROOT = Path(tempfile.mkdtemp(prefix="hermeneus_pytest_"))
os.environ["HERMENEUS_DATA_DIR"] = str(_TEST_DATA_ROOT)
os.environ["HERMENEUS_DB_PATH"] = str(_TEST_DATA_ROOT / "test_hermeneus.db")
os.environ["PRIVATE_UPLOAD_DIR"] = str(_TEST_DATA_ROOT / "private_uploads")
os.environ.setdefault("AUTH_SECRET_KEY", "pytest-ephemeral-secret-key-at-least-32-chars")
# Keep rate limits generous by default across 36+ suite tests; explicit test resets/overrides limiter
os.environ.setdefault("AUTH_RATE_LIMIT_PER_MIN", "500")
os.environ.setdefault("UPLOAD_RATE_LIMIT_PER_MIN", "500")
# Keep offline test suite deterministic without calling developer .env external AI APIs
for _key_var in (
    "GEMINI_API_KEY",
    "GROQ_API_KEY",
    "CEREBRAS_API_KEY",
    "OPENROUTER_API_KEY",
    "HUGGINGFACE_API_KEY",
    "SARVAM_API_KEY",
):
    os.environ[_key_var] = ""
os.environ.setdefault("AI_RETRY_BACKOFF_SECONDS", "0.01")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402
from app.db.database import run_migrations  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _cleanup_test_data_dir():
    run_migrations()
    yield
    shutil.rmtree(_TEST_DATA_ROOT, ignore_errors=True)


def make_authenticated_client(label: str = "suite") -> TestClient:
    """Create a TestClient authenticated via JWT HttpOnly cookie as an isolated synthetic user."""
    run_migrations()
    client = TestClient(app)
    unique_email = f"{label}_{uuid.uuid4().hex[:8]}@synthetic.test"
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": f"Test User {label}",
            "email": unique_email,
            "password": "TestPassword123",
        },
    )
    assert resp.status_code == 201, f"Failed test user registration: {resp.text}"
    return client
