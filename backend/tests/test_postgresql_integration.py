"""Real PostgreSQL integration tests using a disposable local PostgreSQL cluster."""

import io
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time

from docx import Document
from fastapi.testclient import TestClient
import pytest

from app.db.database import (
    _INITIALIZED_PG_DSNS,
    _translate_qmark_to_pyformat,
    close_db_pools,
    get_db_connection,
    run_migrations,
)
from app.main import app


def _find_pg_bin(name: str) -> str | None:
    return shutil.which(name) or (f"/opt/homebrew/bin/{name}" if Path(f"/opt/homebrew/bin/{name}").exists() else None)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _make_synthetic_docx(hb_value: str, report_date: str) -> bytes:
    doc = Document()
    doc.add_paragraph("Patient Name: PG Integration Synthetic")
    doc.add_paragraph(f"Report Date: {report_date}")
    doc.add_paragraph("Specimen: EDTA blood")
    tbl = doc.add_table(rows=1, cols=5)
    for idx, col in enumerate(["Parameter", "Result", "Unit", "Reference Range", "Flag"]):
        tbl.rows[0].cells[idx].text = col
    row = tbl.add_row().cells
    row[0].text = "Hemoglobin"
    row[1].text = hb_value
    row[2].text = "g/dL"
    row[3].text = "13.0-17.0"
    row[4].text = "LOW" if float(hb_value) < 13.0 else ""
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_qmark_translator_preserves_quoted_literals_and_escapes_percent():
    sql = "SELECT * FROM reports WHERE filename LIKE ? AND note = 'is this ok?' AND pct = '100%'"
    assert (
        _translate_qmark_to_pyformat(sql)
        == "SELECT * FROM reports WHERE filename LIKE %s AND note = 'is this ok?' AND pct = '100%'"
    )
    assert _translate_qmark_to_pyformat("SELECT 100 % 3 FROM x WHERE id = ?") == "SELECT 100 %% 3 FROM x WHERE id = %s"


@pytest.fixture(scope="module")
def disposable_postgres_dsn():
    env_dsn = (os.getenv("POSTGRES_TEST_URL") or "").strip()
    if env_dsn:
        yield env_dsn
        close_db_pools()
        return

    initdb_bin = _find_pg_bin("initdb")
    pg_ctl_bin = _find_pg_bin("pg_ctl")
    psql_bin = _find_pg_bin("psql")
    if not (initdb_bin and pg_ctl_bin and psql_bin):
        pytest.skip("Local PostgreSQL binaries (initdb/pg_ctl/psql) not available.")

    # Use short path under /tmp so macOS Unix domain socket stays well below 104-char limit
    pg_dir = tempfile.mkdtemp(prefix="hpg_", dir="/tmp")
    data_dir = os.path.join(pg_dir, "data")
    log_file = os.path.join(pg_dir, "postgres.log")
    port = _free_port()

    try:
        subprocess.run(
            [initdb_bin, "-D", data_dir, "-U", "postgres", "-A", "trust", "--encoding=UTF8"],
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            [
                pg_ctl_bin,
                "-D",
                data_dir,
                "-l",
                log_file,
                "-o",
                f"-p {port} -k {pg_dir}",
                "start",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        dsn = f"postgresql://postgres@127.0.0.1:{port}/postgres"
        # Wait briefly until ready
        for _ in range(20):
            probe = subprocess.run(
                [psql_bin, "-h", "127.0.0.1", "-p", str(port), "-U", "postgres", "-d", "postgres", "-c", "SELECT 1;"],
                capture_output=True,
                text=True,
            )
            if probe.returncode == 0:
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("Disposable PostgreSQL did not become ready.")

        yield dsn
    finally:
        close_db_pools()
        subprocess.run([pg_ctl_bin, "-D", data_dir, "-m", "immediate", "stop"], capture_output=True)
        shutil.rmtree(pg_dir, ignore_errors=True)


def test_full_hermeneus_lifecycle_on_real_postgresql(disposable_postgres_dsn, monkeypatch, tmp_path):
    from app.services.ai_providers import LocalDeterministicProvider

    monkeypatch.setenv("DATABASE_URL", disposable_postgres_dsn)
    monkeypatch.setattr("app.services.storage_service.PRIVATE_UPLOAD_DIR", tmp_path / "pg_uploads")
    monkeypatch.setattr(
        "app.services.explanation_service.build_configured_providers",
        lambda: [LocalDeterministicProvider()],
    )
    _INITIALIZED_PG_DSNS.discard(disposable_postgres_dsn)

    run_migrations()

    # Verify versioned migrations applied cleanly
    with get_db_connection() as conn:
        versions = [
            r["version"]
            for r in conn.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall()
        ]
        assert versions == [1, 2, 3]

    alice = TestClient(app)
    bob = TestClient(app)

    # 1. Register & auth
    reg_a = alice.post(
        "/api/auth/register",
        json={"full_name": "PG Alice", "email": "pg_alice@example.com", "password": "StrongPassword123!"},
    )
    assert reg_a.status_code == 201
    assert alice.post(
        "/api/auth/register",
        json={"full_name": "PG Alice", "email": "pg_alice@example.com", "password": "StrongPassword123!"},
    ).status_code == 409

    reg_b = bob.post(
        "/api/auth/register",
        json={"full_name": "PG Bob", "email": "pg_bob@example.com", "password": "StrongPassword123!"},
    )
    assert reg_b.status_code == 201

    # 2. Upload 2 reports for Alice
    up1 = alice.post(
        "/api/reports/upload",
        files={
            "file": (
                "pg_r1.docx",
                _make_synthetic_docx("12.2", "2026-12-01"),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert up1.status_code == 200
    r1_id = up1.json()["report_id"]

    up2 = alice.post(
        "/api/reports/upload",
        files={
            "file": (
                "pg_r2.docx",
                _make_synthetic_docx("13.8", "2026-12-15"),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert up2.status_code == 200
    r2_id = up2.json()["report_id"]

    # 3. Dashboard, History & Search
    dash = alice.get("/api/dashboard")
    assert dash.status_code == 200
    assert dash.json()["summary"]["total_reports"] == 2
    assert len(dash.json()["recent_activity"]) >= 2

    hist = alice.get("/api/reports?q=pg_r1")
    assert hist.status_code == 200
    assert hist.json()["total"] == 1

    # 4. User Isolation / IDOR on PostgreSQL
    assert bob.get(f"/api/reports/{r1_id}").status_code == 404
    assert bob.get(f"/api/reports/{r1_id}/xai").status_code == 404
    assert bob.delete(f"/api/reports/{r1_id}").status_code == 404
    assert bob.post("/api/reports/timeline/compare", json={"report_ids": [r1_id, r2_id]}).status_code == 404

    # 5. XAI & Explanation caching (tests ON CONFLICT DO UPDATE upsert on PostgreSQL)
    exp1 = alice.post(f"/api/reports/{r1_id}/explain", json={"language": "en"})
    assert exp1.status_code == 200
    exp2 = alice.post(f"/api/reports/{r1_id}/explain", json={"language": "en", "regenerate": True})
    assert exp2.status_code == 200
    xai_r = alice.get(f"/api/reports/{r1_id}/xai?language=en")
    assert xai_r.status_code == 200

    # 6. Health Timeline comparison
    cmp_r = alice.post("/api/reports/timeline/compare", json={"report_ids": [r1_id, r2_id], "language": "en"})
    assert cmp_r.status_code == 200
    assert cmp_r.json()["comparable_parameters"][0]["parameter_name"] == "Hemoglobin"
    assert cmp_r.json()["comparable_parameters"][0]["absolute_change"] == pytest.approx(1.6)

    # 7. Simulate temporary connection loss (terminate pooled backend sessions) and verify auto-recovery
    with get_db_connection() as conn:
        conn.execute(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
            "WHERE datname = current_database() AND pid <> pg_backend_pid()"
        )

    health = alice.get("/api/health")
    assert health.status_code == 200
    assert alice.get("/api/reports").json()["total"] == 2

    # 8. Cascade account deletion
    del_acc = alice.request("DELETE", "/api/auth/account", json={"password": "StrongPassword123!"})
    assert del_acc.status_code == 200
    assert alice.get("/api/auth/me").status_code == 401
