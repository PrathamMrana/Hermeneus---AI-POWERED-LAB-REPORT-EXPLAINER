"""Integration tests for POST /api/reports/upload endpoint."""

import io
from pathlib import Path
import zipfile
from docx import Document
from fastapi.testclient import TestClient

from app.core.config import MAX_UPLOAD_SIZE_BYTES
from tests.conftest import make_authenticated_client

client = make_authenticated_client("upload_api")

DOCX_MIME = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


def _make_docx(paragraphs: list[str], table_rows: list[list[str]] | None = None) -> bytes:
    doc = Document()
    for p in paragraphs:
        doc.add_paragraph(p)
    if table_rows:
        tbl = doc.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        for r_idx, row in enumerate(table_rows):
            for c_idx, val in enumerate(row):
                tbl.cell(r_idx, c_idx).text = val
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_upload_valid_table_and_paragraph_docx():
    payload = _make_docx(
        paragraphs=[
            "Report ID: RPT-404",
            "Synthetic Laboratory Report",
            "Glucose: 95 mg/dL (70 - 99)",
        ],
        table_rows=[
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Sample Hemoglobin", "13.5", "g/dL", "12.0 - 16.0"],
            ["Sample Marker", "4.2", "mmol/L", ""],
        ],
    )
    response = client.post(
        "/api/reports/upload",
        files={"file": ("synthetic_report.docx", payload, DOCX_MIME)},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["filename"] == "synthetic_report.docx"
    assert body["metadata"]["fields"]["report_id"] == "RPT-404"
    assert body["parameter_count"] == 3
    assert body["parameters"][0]["parameter"] == "Sample Hemoglobin"
    assert body["parameters"][0]["extraction_status"] == "complete"
    assert body["parameters"][1]["reference_range"] is None
    assert body["parameters"][1]["extraction_status"] == "partial"
    assert body["parameters"][2]["parameter"] == "Glucose"
    assert body["document_structure"]["table_count"] == 1


def test_upload_sample_data_docx_from_repo():
    sample_path = (
        Path(__file__).resolve().parents[2]
        / "sample-data"
        / "sample_lab_report.docx"
    )
    assert sample_path.exists()
    response = client.post(
        "/api/reports/upload",
        files={"file": ("sample_lab_report.docx", sample_path.read_bytes(), DOCX_MIME)},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["report_type"] == "laboratory_parameters"
    assert body["narrative_findings"] == []
    assert body["parameter_count"] == 3
    assert body["complete_count"] == 2
    assert body["partial_count"] == 1
    assert body["parameters"][0]["parameter"] == "Sample Parameter A"
    assert body["parameters"][2]["reference_range"] is None


def test_rejects_corrupted_pdf_and_unsupported_uploads():
    corrupted_pdf = client.post(
        "/api/reports/upload",
        files={"file": ("report.pdf", b"%PDF-1.7 test", "application/pdf")},
    )
    assert corrupted_pdf.status_code == 400

    img_resp = client.post(
        "/api/reports/upload",
        files={"file": ("scan.png", b"\x89PNG\r\n\x1a\n", "image/png")},
    )
    assert img_resp.status_code == 400
    assert "Unsupported file type" in img_resp.json()["detail"]


def test_rejects_disguised_non_docx_and_corrupted_docx():
    disguised = client.post(
        "/api/reports/upload",
        files={"file": ("fake.docx", b"%PDF-1.7 disguised pdf", DOCX_MIME)},
    )
    assert disguised.status_code == 400
    assert "Invalid DOCX" in disguised.json()["detail"]

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("hello.txt", "not a word doc")
    missing_xml = client.post(
        "/api/reports/upload",
        files={"file": ("broken.docx", buf.getvalue(), DOCX_MIME)},
    )
    assert missing_xml.status_code == 400
    assert "Invalid DOCX structure" in missing_xml.json()["detail"]


def test_rejects_empty_docx():
    resp = client.post(
        "/api/reports/upload",
        files={"file": ("empty.docx", b"", DOCX_MIME)},
    )
    assert resp.status_code == 400
    assert "empty" in resp.json()["detail"].lower()


def test_rejects_oversized_docx():
    oversized = b"0" * (MAX_UPLOAD_SIZE_BYTES + 1)
    resp = client.post(
        "/api/reports/upload",
        files={"file": ("huge.docx", oversized, DOCX_MIME)},
    )
    assert resp.status_code == 413
    assert "10 MB" in resp.json()["detail"]
