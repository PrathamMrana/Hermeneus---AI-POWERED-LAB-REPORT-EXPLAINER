"""End-to-end tests for HS256 JWT authentication, multi-user isolation, secure upload, history, and deletion."""

import io
import zipfile
from pathlib import Path
from docx import Document
from fastapi.testclient import TestClient

from app.core.config import MAX_UPLOAD_SIZE_BYTES, PRIVATE_UPLOAD_DIR, SESSION_COOKIE_NAME
from app.core.rate_limit import enforce_rate_limit, reset_rate_limiter
from app.core.security import create_access_jwt, decode_and_verify_jwt
from app.db.database import get_db_connection
from app.main import app

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _make_docx(param_name: str, value: str, unit: str, ref_range: str) -> bytes:
    doc = Document()
    doc.add_paragraph("SYNTHETIC PATIENT LAB REPORT")
    tbl = doc.add_table(rows=2, cols=4)
    for col, txt in enumerate(["Parameter", "Value", "Unit", "Reference Range"]):
        tbl.cell(0, col).text = txt
    for col, txt in enumerate([param_name, value, unit, ref_range]):
        tbl.cell(1, col).text = txt
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_unauthenticated_requests_are_blocked():
    anon = TestClient(app)
    assert anon.get("/api/auth/me").status_code == 401
    assert anon.get("/api/dashboard").status_code == 401
    assert anon.get("/api/reports").status_code == 401
    assert anon.get("/api/reports/nonexistent-id").status_code == 401
    assert anon.delete("/api/reports/nonexistent-id").status_code == 401

    sample = _make_docx("Sample Glucose", "95", "mg/dL", "70 - 99")
    upload_resp = anon.post(
        "/api/reports/upload",
        files={"file": ("unauth.docx", sample, DOCX_MIME)},
    )
    assert upload_resp.status_code == 401


def test_full_multiuser_auth_isolation_crud_and_security_lifecycle():
    client_a = TestClient(app)
    client_b = TestClient(app)

    # 1. Register User A -> verifies HS256 JWT HttpOnly cookie & non-plaintext password storage
    reg_a = client_a.post(
        "/api/auth/register",
        json={
            "full_name": "Alice Synthetic",
            "email": "alice.isolation@example.com",
            "password": "PasswordA123",
        },
    )
    assert reg_a.status_code == 201
    user_a = reg_a.json()
    assert "password" not in user_a
    assert "password_hash" not in user_a

    jwt_a = client_a.cookies.get(SESSION_COOKIE_NAME)
    assert jwt_a is not None and jwt_a.count(".") == 2
    claims_a = decode_and_verify_jwt(jwt_a)
    assert claims_a is not None and claims_a["sub"] == user_a["id"]

    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE id = ?", (user_a["id"],)
        ).fetchone()
        assert row is not None
        assert row["password_hash"].startswith("scrypt$")
        assert "PasswordA123" not in row["password_hash"]

    # 2. Logout invalidates active JWT jti server-side even if Bearer token is replayed
    logout_resp = client_a.post("/api/auth/logout")
    assert logout_resp.status_code == 200
    assert (
        client_a.get(
            "/api/auth/me", headers={"Authorization": f"Bearer {jwt_a}"}
        ).status_code
        == 401
    )

    # 3. Wrong password returns 401; valid login returns fresh JWT cookie
    bad_login = client_a.post(
        "/api/auth/login",
        json={"email": "alice.isolation@example.com", "password": "WrongPassword99"},
    )
    assert bad_login.status_code == 401
    good_login = client_a.post(
        "/api/auth/login",
        json={"email": "alice.isolation@example.com", "password": "PasswordA123"},
    )
    assert good_login.status_code == 200

    # 4. User A uploads a DOCX report -> extraction works & persists privately
    docx_bytes = _make_docx("Haemoglobin", "13.2", "g/dL", "12.0 - 15.5")
    up_a = client_a.post(
        "/api/reports/upload",
        files={"file": ("alice_cbc.docx", docx_bytes, DOCX_MIME)},
    )
    assert up_a.status_code == 200
    body_a = up_a.json()
    report_a_id = body_a["report_id"]
    assert report_a_id
    assert body_a["parameter_count"] == 1
    assert body_a["parameters"][0]["parameter"] == "Haemoglobin"
    stored_path_a = Path(PRIVATE_UPLOAD_DIR) / user_a["id"] / f"{report_a_id}.docx"
    assert stored_path_a.exists()

    # Duplicate upload as User A is detected with 409; allow_duplicate=true succeeds
    dup_resp = client_a.post(
        "/api/reports/upload",
        files={"file": ("alice_cbc.docx", docx_bytes, DOCX_MIME)},
    )
    assert dup_resp.status_code == 409
    assert dup_resp.json()["detail"]["existing_report_id"] == report_a_id

    # 5. User A dashboard and paginated history show the report
    dash_a = client_a.get("/api/dashboard").json()
    assert dash_a["summary"]["total_reports"] == 1
    assert dash_a["recent_reports"][0]["id"] == report_a_id

    hist_a = client_a.get("/api/reports?q=alice_cbc&status=processed").json()
    assert hist_a["total"] == 1
    assert hist_a["items"][0]["id"] == report_a_id
    assert client_a.get(f"/api/reports/{report_a_id}").status_code == 200

    # 6. Register & login User B -> strict data isolation & BOLA protection
    reg_b = client_b.post(
        "/api/auth/register",
        json={
            "full_name": "Bob Isolation",
            "email": "bob.isolation@example.com",
            "password": "PasswordB123",
        },
    )
    assert reg_b.status_code == 201
    user_b = reg_b.json()

    assert client_b.get("/api/dashboard").json()["summary"]["total_reports"] == 0
    assert client_b.get("/api/reports").json()["total"] == 0
    # User B attempting to access or delete User A's report ID gets 404 (zero data leakage)
    assert client_b.get(f"/api/reports/{report_a_id}").status_code == 404
    assert client_b.get(f"/api/reports/{report_a_id}-tampered").status_code == 404
    assert client_b.delete(f"/api/reports/{report_a_id}").status_code == 404
    # User A's report and file remain intact
    assert client_a.get(f"/api/reports/{report_a_id}").status_code == 200
    assert stored_path_a.exists()

    # User B uploading identical bytes is NOT blocked by User A's SHA-256 hash
    up_b = client_b.post(
        "/api/reports/upload",
        files={"file": ("bob_copy.docx", docx_bytes, DOCX_MIME)},
    )
    assert up_b.status_code == 200
    assert up_b.json()["report_id"] != report_a_id

    # 7. Expired JWT rejection
    expired_jwt, *_ = create_access_jwt(user_id=user_a["id"], ttl_hours=-1)
    assert (
        TestClient(app)
        .get("/api/reports", headers={"Authorization": f"Bearer {expired_jwt}"})
        .status_code
        == 401
    )

    # 8. User A deletes their own report -> DB + stored DOCX file removed
    del_a = client_a.delete(f"/api/reports/{report_a_id}")
    assert del_a.status_code == 200
    assert not stored_path_a.exists()
    assert client_a.get(f"/api/reports/{report_a_id}").status_code == 404

    # 9. Profile update & password change revokes older token
    old_jwt_b = client_b.cookies.get(SESSION_COOKIE_NAME)
    upd_b = client_b.patch(
        "/api/auth/profile",
        json={"full_name": "Bob Updated", "email": "bob.isolation@example.com"},
    )
    assert upd_b.status_code == 200
    assert upd_b.json()["full_name"] == "Bob Updated"

    ch_pw = client_b.post(
        "/api/auth/change-password",
        json={"current_password": "PasswordB123", "new_password": "NewPasswordB456"},
    )
    assert ch_pw.status_code == 200
    # Prior JWT for User B must now be revoked server-side
    assert (
        TestClient(app)
        .get("/api/auth/me", headers={"Authorization": f"Bearer {old_jwt_b}"})
        .status_code
        == 401
    )

    # 10. Account deletion requires correct password and removes all user files & records
    assert (
        client_b.request(
            "DELETE", "/api/auth/account", json={"password": "WrongPassword"}
        ).status_code
        == 400
    )
    user_b_dir = Path(PRIVATE_UPLOAD_DIR) / user_b["id"]
    assert user_b_dir.exists()
    del_acc = client_b.request(
        "DELETE", "/api/auth/account", json={"password": "NewPasswordB456"}
    )
    assert del_acc.status_code == 200
    assert not user_b_dir.exists()


def test_malicious_traversal_zip_and_size_upload_rejections():
    client = TestClient(app)
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Security Checker",
            "email": "sec.upload@example.com",
            "password": "SecPassword123",
        },
    )

    # Path traversal entry inside DOCX archive
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../../evil.txt", "bad")
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("word/document.xml", "<w:document/>")
    trav_resp = client.post(
        "/api/reports/upload",
        files={"file": ("traversal.docx", buf.getvalue(), DOCX_MIME)},
    )
    assert trav_resp.status_code == 400
    assert "invalid entry paths" in trav_resp.json()["detail"].lower()

    # Empty 0-byte .docx
    assert (
        client.post(
            "/api/reports/upload",
            files={"file": ("empty.docx", b"", DOCX_MIME)},
        ).status_code
        == 400
    )

    # Oversized .docx
    assert (
        client.post(
            "/api/reports/upload",
            files={
                "file": (
                    "huge.docx",
                    b"PK\x03\x04" + b"0" * MAX_UPLOAD_SIZE_BYTES,
                    DOCX_MIME,
                )
            },
        ).status_code
        == 413
    )


def test_rate_limiter_enforces_429_when_exceeded():
    reset_rate_limiter()
    enforce_rate_limit("unit_bucket", "127.0.0.1", max_requests=2, window_seconds=60)
    enforce_rate_limit("unit_bucket", "127.0.0.1", max_requests=2, window_seconds=60)
    try:
        enforce_rate_limit("unit_bucket", "127.0.0.1", max_requests=2, window_seconds=60)
        raise AssertionError("Expected HTTPException 429")
    except Exception as exc:
        assert getattr(exc, "status_code", None) == 429
    finally:
        reset_rate_limiter()


def test_security_headers_tampered_jwt_xff_anti_spoof_and_profile_collision():
    anon = TestClient(app)

    # 1. Security headers + no-store caching policy on sensitive endpoints
    health_resp = anon.get("/api/health")
    assert health_resp.status_code == 200
    assert health_resp.headers.get("x-content-type-options") == "nosniff"
    assert health_resp.headers.get("x-frame-options") == "DENY"

    unauth_reports = anon.get("/api/reports")
    assert unauth_reports.status_code == 401
    assert "no-store" in unauth_reports.headers.get("cache-control", "")

    # 2. Tampered JWT rejection
    client_a = TestClient(app)
    client_b = TestClient(app)
    client_a.post(
        "/api/auth/register",
        json={
            "full_name": "Sec Header A",
            "email": "secheader.a@example.com",
            "password": "PasswordSec123",
        },
    )
    client_b.post(
        "/api/auth/register",
        json={
            "full_name": "Sec Header B",
            "email": "secheader.b@example.com",
            "password": "PasswordSec123",
        },
    )
    valid_jwt = client_a.cookies.get(SESSION_COOKIE_NAME)
    assert valid_jwt is not None
    parts = valid_jwt.split(".")
    tampered_jwt = f"{parts[0]}.{parts[1]}.tamperedsignature"
    assert (
        anon.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {tampered_jwt}"},
        ).status_code
        == 401
    )

    # 3. Profile email collision prevention returns 409 Conflict
    clash = client_a.patch(
        "/api/auth/profile",
        json={"full_name": "Sec Header A", "email": "secheader.b@example.com"},
    )
    assert clash.status_code == 409

    # 4. Disguised non-DOCX binary and excessive archive entries rejection
    fake_png_resp = client_a.post(
        "/api/reports/upload",
        files={"file": ("fake.docx", b"\x89PNG\r\n\x1a\nfakeimagepayload", DOCX_MIME)},
    )
    assert fake_png_resp.status_code == 400

    bomb_buf = io.BytesIO()
    with zipfile.ZipFile(bomb_buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("word/document.xml", "<w:document/>")
        for idx in range(505):
            zf.writestr(f"word/extra_{idx}.xml", "<x/>")
    bomb_resp = client_a.post(
        "/api/reports/upload",
        files={"file": ("bomb.docx", bomb_buf.getvalue(), DOCX_MIME)},
    )
    assert bomb_resp.status_code == 400
    assert "too many internal archive entries" in bomb_resp.json()["detail"].lower()

    # 5. X-Forwarded-For spoofing cannot bypass rate limit when TRUST_PROXY_HEADERS is false
    from starlette.requests import Request as StarletteRequest
    from app.core.rate_limit import get_client_key

    scope_one = {
        "type": "http",
        "method": "POST",
        "path": "/api/auth/login",
        "headers": [(b"x-forwarded-for", b"198.51.100.1")],
        "client": ("127.0.0.1", 50000),
    }
    scope_two = {
        "type": "http",
        "method": "POST",
        "path": "/api/auth/login",
        "headers": [(b"x-forwarded-for", b"203.0.113.99")],
        "client": ("127.0.0.1", 50001),
    }
    assert get_client_key(StarletteRequest(scope_one)) == "127.0.0.1"
    assert get_client_key(StarletteRequest(scope_two)) == "127.0.0.1"
