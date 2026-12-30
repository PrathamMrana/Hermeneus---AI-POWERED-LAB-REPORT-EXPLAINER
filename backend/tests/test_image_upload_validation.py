"""Focused tests for Day 1 image upload validation (.jpg, .jpeg, .png) without OCR."""

import io

from docx import Document
from fastapi.testclient import TestClient
from PIL import Image
import pytest

from app.core.config import MAX_UPLOAD_SIZE_BYTES, PRIVATE_UPLOAD_DIR
from app.main import app
from tests.conftest import make_authenticated_client

DOCX_MIME = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


def _make_image_bytes(fmt: str, size: tuple[int, int] = (64, 48), color: tuple[int, int, int] = (240, 245, 250)) -> bytes:
    img = Image.new("RGB", size, color=color)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def _make_docx_bytes() -> bytes:
    doc = Document()
    doc.add_paragraph("Report ID: RPT-IMG-COMPAT-1")
    tbl = doc.add_table(rows=2, cols=4)
    for c_idx, val in enumerate(["Parameter", "Value", "Unit", "Reference Range"]):
        tbl.cell(0, c_idx).text = val
    for c_idx, val in enumerate(["Hemoglobin", "13.4", "g/dL", "12.0 - 16.0"]):
        tbl.cell(1, c_idx).text = val
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.mark.parametrize(
    ("filename", "pil_format", "mime_type", "expected_source_format"),
    [
        ("lab_scan.jpg", "JPEG", "image/jpeg", "jpg"),
        ("lab_scan.jpeg", "JPEG", "image/jpeg", "jpeg"),
        ("lab_scan.png", "PNG", "image/png", "png"),
    ],
)
def test_upload_valid_images_accepted_without_ocr(
    filename: str,
    pil_format: str,
    mime_type: str,
    expected_source_format: str,
):
    client = make_authenticated_client(f"img_valid_{expected_source_format}")
    payload = _make_image_bytes(pil_format)

    resp = client.post(
        "/api/reports/upload",
        files={"file": (filename, payload, mime_type)},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["success"] is True
    assert body["filename"] == filename
    assert body["source_format"] == expected_source_format
    assert body["file_size_bytes"] == len(payload)
    assert body["report_type"] == "unstructured_or_empty"
    assert body["extracted_text"] == ""
    assert body["parameter_count"] == 0
    assert body["parameters"] == []
    assert body["document_structure"]["has_images"] is True
    assert any("ocr" in w.lower() for w in body["warnings"])

    me = client.get("/api/auth/me").json()
    stored_path = PRIVATE_UPLOAD_DIR / me["id"] / f"{body['report_id']}.{expected_source_format}"
    assert stored_path.is_file()
    assert stored_path.read_bytes() == payload


@pytest.mark.parametrize(
    ("filename", "mime_type"),
    [
        ("scan.gif", "image/gif"),
        ("scan.webp", "image/webp"),
        ("scan.bmp", "image/bmp"),
        ("scan.svg", "image/svg+xml"),
        ("payload.exe", "application/octet-stream"),
    ],
)
def test_rejects_unsupported_image_extensions(filename: str, mime_type: str):
    client = make_authenticated_client("img_unsupported")
    resp = client.post(
        "/api/reports/upload",
        files={"file": (filename, b"not allowed", mime_type)},
    )
    assert resp.status_code == 400
    assert "Unsupported file type" in resp.json()["detail"]


@pytest.mark.parametrize(
    ("filename", "pil_format", "bad_mime"),
    [
        ("mismatch.jpg", "JPEG", "image/png"),
        ("mismatch.jpeg", "JPEG", "text/plain"),
        ("mismatch.png", "PNG", "image/jpeg"),
        ("mismatch2.png", "PNG", "application/pdf"),
    ],
)
def test_rejects_mime_type_mismatches(filename: str, pil_format: str, bad_mime: str):
    client = make_authenticated_client("img_mime_mismatch")
    payload = _make_image_bytes(pil_format)
    resp = client.post(
        "/api/reports/upload",
        files={"file": (filename, payload, bad_mime)},
    )
    assert resp.status_code == 400
    assert "MIME type" in resp.json()["detail"]


def test_rejects_spoofed_and_corrupted_image_content():
    client = make_authenticated_client("img_corrupt")
    jpeg_bytes = _make_image_bytes("JPEG")
    png_bytes = _make_image_bytes("PNG")

    # 1. JPEG content disguised with .png extension
    resp1 = client.post(
        "/api/reports/upload",
        files={"file": ("spoof.png", jpeg_bytes, "image/png")},
    )
    assert resp1.status_code == 400
    assert "signature" in resp1.json()["detail"].lower()

    # 2. PNG content disguised with .jpg extension
    resp2 = client.post(
        "/api/reports/upload",
        files={"file": ("spoof.jpg", png_bytes, "image/jpeg")},
    )
    assert resp2.status_code == 400
    assert "signature" in resp2.json()["detail"].lower()

    # 3. Plain text renamed to .png
    resp3 = client.post(
        "/api/reports/upload",
        files={"file": ("fake.png", b"just some plain text", "image/png")},
    )
    assert resp3.status_code == 400

    # 4. Truncated / corrupted PNG (valid header, invalid body)
    resp4 = client.post(
        "/api/reports/upload",
        files={"file": ("broken.png", b"\x89PNG\r\n\x1a\n\x00\x00\x00", "image/png")},
    )
    assert resp4.status_code == 400
    assert "corrupted" in resp4.json()["detail"].lower()

    # 5. Truncated / corrupted JPEG (valid header, truncated body)
    resp5 = client.post(
        "/api/reports/upload",
        files={"file": ("broken.jpg", jpeg_bytes[:20], "image/jpeg")},
    )
    assert resp5.status_code == 400
    assert "corrupted" in resp5.json()["detail"].lower()


@pytest.mark.parametrize(
    ("filename", "mime_type"),
    [
        ("empty.jpg", "image/jpeg"),
        ("empty.jpeg", "image/jpeg"),
        ("empty.png", "image/png"),
    ],
)
def test_rejects_empty_image_files(filename: str, mime_type: str):
    client = make_authenticated_client("img_empty")
    resp = client.post(
        "/api/reports/upload",
        files={"file": (filename, b"", mime_type)},
    )
    assert resp.status_code == 400
    assert "empty" in resp.json()["detail"].lower()


def test_rejects_oversized_image_file():
    client = make_authenticated_client("img_oversized")
    oversized = b"\x89PNG\r\n\x1a\n" + (b"\x00" * MAX_UPLOAD_SIZE_BYTES)
    resp = client.post(
        "/api/reports/upload",
        files={"file": ("huge.png", oversized, "image/png")},
    )
    assert resp.status_code == 413
    assert "10 MB" in resp.json()["detail"]


def test_path_traversal_filename_sanitized_and_auth_required():
    unauth = TestClient(app)
    png_bytes = _make_image_bytes("PNG")
    unauth_resp = unauth.post(
        "/api/reports/upload",
        files={"file": ("report.png", png_bytes, "image/png")},
    )
    assert unauth_resp.status_code == 401

    client = make_authenticated_client("img_traversal")
    resp = client.post(
        "/api/reports/upload",
        files={"file": ("../../etc/report.png", png_bytes, "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["filename"] == "report.png"
    me = client.get("/api/auth/me").json()
    stored_path = (PRIVATE_UPLOAD_DIR / me["id"] / f"{body['report_id']}.png").resolve()
    assert stored_path.is_file()
    assert stored_path.parent == (PRIVATE_UPLOAD_DIR / me["id"]).resolve()


def test_existing_docx_upload_still_works():
    client = make_authenticated_client("img_docx_compat")
    resp = client.post(
        "/api/reports/upload",
        files={"file": ("compat.docx", _make_docx_bytes(), DOCX_MIME)},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["success"] is True
    assert body["source_format"] == "docx"
    assert body["parameter_count"] == 1
    assert body["parameters"][0]["parameter"] == "Hemoglobin"
