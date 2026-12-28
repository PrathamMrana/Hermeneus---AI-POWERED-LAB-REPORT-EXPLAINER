"""Comprehensive multi-format upload, security, extraction, and Health Timeline tests."""

import io
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

from docx import Document
from PIL import Image
from pypdf import PdfWriter

from app.core.config import MAX_UPLOAD_SIZE_BYTES, PRIVATE_UPLOAD_DIR
from tests.conftest import make_authenticated_client

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _make_docx_bytes(paragraphs: list[str], rows: list[list[str]]) -> bytes:
    doc = Document()
    for p in paragraphs:
        doc.add_paragraph(p)
    tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            tbl.cell(r_idx, c_idx).text = val
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _build_minimal_pdf(pages_streams: list[str], *, encrypt_password: str | None = None) -> bytes:
    """Build a valid standards-compliant multi-page PDF with Helvetica text and vector table lines."""
    objects: list[bytes] = []

    def add_obj(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    font_obj_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    page_obj_ids: list[int] = []
    pages_placeholder_id = add_obj(b"PLACEHOLDER")

    for stream_text in pages_streams:
        stream_bytes = stream_text.encode("latin-1")
        content_id = add_obj(
            f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream"
        )
        page_id = add_obj(
            (
                f"<< /Type /Page /Parent {pages_placeholder_id} 0 R "
                f"/MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 {font_obj_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_obj_ids.append(page_id)

    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)
    objects[pages_placeholder_id - 1] = (
        f"<< /Type /Pages /Kids [{kids_str}] /Count {len(page_obj_ids)} >>".encode("ascii")
    )
    catalog_id = add_obj(f"<< /Type /Catalog /Pages {pages_placeholder_id} 0 R >>".encode("ascii"))

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for idx, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{idx} 0 obj\n".encode("ascii"))
        out.extend(body)
        out.extend(b"\nendobj\n")

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("ascii")
    )

    if encrypt_password:
        writer = PdfWriter(clone_from=io.BytesIO(bytes(out)))
        writer.encrypt(encrypt_password)
        ebuf = io.BytesIO()
        writer.write(ebuf)
        return ebuf.getvalue()
    return bytes(out)


def _pdf_table_page_stream() -> str:
    # Header + ruled 4-column table on page 1
    cmds = [
        "BT /F1 11 Tf 40 740 Td (HERMENEUS SYNTHETIC LAB REPORT) Tj ET",
        "BT /F1 10 Tf 40 722 Td (Collection Date: 2026-01-10) Tj ET",
        "BT /F1 10 Tf 40 706 Td (Specimen: Whole Blood) Tj ET",
    ]
    xs = [40, 200, 310, 410, 560]
    ys = [680, 655, 630, 605]
    # Horizontal & vertical table borders so pdfplumber detects structured cells
    for y in ys:
        cmds.append(f"0.5 w {xs[0]} {y} m {xs[-1]} {y} l S")
    for x in xs:
        cmds.append(f"0.5 w {x} {ys[0]} m {x} {ys[-1]} l S")

    rows = [
        ["Parameter", "Value", "Unit", "Reference Range"],
        ["Hemoglobin", "10.2", "g/dL", "12.0 - 15.5"],
        ["Fasting Blood Glucose", "125", "mg/dL", "70 - 99"],
    ]
    for r_i, row in enumerate(rows):
        ty = ys[r_i] - 16
        for c_i, cell in enumerate(row):
            tx = xs[c_i] + 6
            cmds.append(f"BT /F1 10 Tf {tx} {ty} Td ({cell}) Tj ET")
    return "\n".join(cmds)


def _make_scanned_pdf_bytes() -> bytes:
    img = Image.new("RGB", (300, 120), color=(240, 240, 240))
    buf = io.BytesIO()
    img.save(buf, format="PDF")
    return buf.getvalue()


def _make_odt_bytes(paragraphs: list[str], rows: list[list[str]]) -> bytes:
    meta_xml = """<?xml version="1.0" encoding="UTF-8"?>
<office:document-meta xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
 xmlns:dc="http://purl.org/dc/elements/1.1/">
  <office:meta><dc:title>Synthetic ODT Lab Report</dc:title></office:meta>
</office:document-meta>"""

    p_xml = "".join(f"<text:p>{p}</text:p>" for p in paragraphs)
    tr_xml = ""
    for row in rows:
        cells = "".join(
            f'<table:table-cell office:value-type="string"><text:p>{c}</text:p></table:table-cell>'
            for c in row
        )
        tr_xml += f"<table:table-row>{cells}</table:table-row>"

    content_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document-content
 xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
 xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
 xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0">
  <office:body>
    <office:text>
      {p_xml}
      <table:table table:name="LabResults">
        {tr_xml}
      </table:table>
    </office:text>
  </office:body>
</office:document-content>"""

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("mimetype", "application/vnd.oasis.opendocument.text")
        zf.writestr("meta.xml", meta_xml)
        zf.writestr("content.xml", content_xml)
    return buf.getvalue()


def _make_rtf_with_table_bytes() -> bytes:
    rtf = (
        r"{\rtf1\ansi\deff0"
        r"{\fonttbl{\f0 Helvetica;}}"
        r"{\info{\title Synthetic RTF Report}}"
        r"Collection Date: 2026-02-15\par "
        r"Specimen: Blood\par "
        r"\trowd\cellx2500\cellx4500\cellx6500\cellx9000 "
        r"Parameter\cell Value\cell Unit\cell Reference Range\cell\row "
        r"\trowd\cellx2500\cellx4500\cellx6500\cellx9000 "
        r"Hemoglobin\cell 11.0\cell g/dL\cell 12.0 - 15.5\cell\row "
        r"\trowd\cellx2500\cellx4500\cellx6500\cellx9000 "
        r"Platelet Count\cell 222\cell x10^3/uL\cell 150 - 450\cell\row "
        r"}"
    )
    return rtf.encode("ascii")


def test_multipage_pdf_table_extraction_and_preservation():
    client = make_authenticated_client("pdf_multipage")
    page2 = "BT /F1 10 Tf 40 720 Td (Platelet Count: 220 x10^3/uL (150 - 450)) Tj ET"
    pdf_bytes = _build_minimal_pdf([_pdf_table_page_stream(), page2])

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("jan_report.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["source_format"] == "pdf"
    assert body["document_structure"]["source_format"] == "pdf"
    assert body["document_structure"]["page_count"] == 2
    assert body["document_structure"]["table_count"] >= 1
    assert body["metadata"]["fields"].get("collection_date") == "2026-01-10"

    by_name = {p["parameter"]: p for p in body["parameters"]}
    assert by_name["Hemoglobin"]["value"] == "10.2"
    assert by_name["Hemoglobin"]["unit"] == "g/dL"
    assert by_name["Hemoglobin"]["reference_range"] == "12.0 - 15.5"
    assert by_name["Fasting Blood Glucose"]["value"] == "125"
    assert by_name["Platelet Count"]["value"] == "220"

    # Stored privately with .pdf extension cleanly
    rid = body["report_id"]
    me = client.get("/api/auth/me").json()
    assert (PRIVATE_UPLOAD_DIR / me["id"] / f"{rid}.pdf").is_file()


def test_txt_rtf_and_odt_extraction_and_cross_format_timeline():
    client = make_authenticated_client("cross_format")

    # 1. TXT upload (Jan 2026) with pipe table & missing value check
    txt_content = (
        "Collection Date: 2026-01-10\n"
        "Specimen: Whole Blood\n"
        "Parameter | Value | Unit | Reference Range\n"
        "Hemoglobin | 10.2 | g/dL | 12.0 - 15.5\n"
        "Ferritin | | ng/mL | 15 - 150\n"
    ).encode("utf-8")
    txt_resp = client.post(
        "/api/reports/upload",
        files={"file": ("jan_lab.txt", txt_content, "text/plain")},
    )
    assert txt_resp.status_code == 200, txt_resp.text
    txt_body = txt_resp.json()
    assert txt_body["source_format"] == "txt"
    txt_params = {p["parameter"]: p for p in txt_body["parameters"]}
    assert txt_params["Hemoglobin"]["value"] == "10.2"
    assert txt_params["Ferritin"]["value"] is None
    assert txt_params["Ferritin"]["extraction_status"] == "partial"

    # 2. RTF upload (Feb 2026) with RTF table
    rtf_resp = client.post(
        "/api/reports/upload",
        files={"file": ("feb_lab.rtf", _make_rtf_with_table_bytes(), "application/rtf")},
    )
    assert rtf_resp.status_code == 200, rtf_resp.text
    rtf_body = rtf_resp.json()
    assert rtf_body["source_format"] == "rtf"
    assert rtf_body["metadata"]["fields"].get("collection_date") == "2026-02-15"
    rtf_params = {p["parameter"]: p for p in rtf_body["parameters"]}
    assert rtf_params["Hemoglobin"]["value"] == "11.0"
    assert rtf_params["Platelet Count"]["value"] == "222"

    # 3. ODT upload (Mar 2026) with OpenDocument table
    odt_bytes = _make_odt_bytes(
        paragraphs=["Collection Date: 2026-03-15", "Specimen: Whole Blood"],
        rows=[
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Hemoglobin", "11.5", "g/dL", "12.0 - 15.5"],
        ],
    )
    odt_resp = client.post(
        "/api/reports/upload",
        files={
            "file": (
                "mar_lab.odt",
                odt_bytes,
                "application/vnd.oasis.opendocument.text",
            )
        },
    )
    assert odt_resp.status_code == 200, odt_resp.text
    odt_body = odt_resp.json()
    assert odt_body["source_format"] == "odt"
    assert odt_body["parameters"][0]["value"] == "11.5"

    # 4. Cross-format Health Timeline comparison across TXT + RTF + ODT reports!
    cmp_resp = client.post(
        "/api/reports/timeline/compare",
        json={
            "report_ids": [txt_body["report_id"], rtf_body["report_id"], odt_body["report_id"]],
            "language": "en",
        },
    )
    assert cmp_resp.status_code == 200, cmp_resp.text
    cmp_data = cmp_resp.json()
    assert cmp_data["summary"]["comparable_count"] == 1
    hb = cmp_data["comparable_parameters"][0]
    assert hb["canonical_key"] == "hemoglobin"
    assert hb["previous_numeric"] == 10.2
    assert hb["latest_numeric"] == 11.5
    assert hb["absolute_change_display"] == "+1.3"
    assert hb["percent_change_display"] == "+12.7%"


def test_legacy_doc_extraction_if_converter_available():
    client = make_authenticated_client("legacy_doc")
    textutil = shutil.which("/usr/bin/textutil") or shutil.which("textutil")
    if not textutil:
        return  # System binary skipped gracefully on platforms lacking textutil

    docx_bytes = _make_docx_bytes(
        paragraphs=["Collection Date: 2026-03-01", "Specimen: Blood"],
        rows=[
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Hemoglobin", "12.4", "g/dL", "12.0 - 15.5"],
        ],
    )
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "src.docx"
        dst = Path(tmp) / "legacy.doc"
        src.write_bytes(docx_bytes)
        subprocess.run([textutil, "-convert", "doc", "-output", str(dst), str(src)], check=True)
        doc_bytes = dst.read_bytes()

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("legacy_report.doc", doc_bytes, "application/msword")},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["source_format"] == "doc"
    assert body["parameters"][0]["parameter"] == "Hemoglobin"
    assert body["parameters"][0]["value"] == "12.4"


def test_pdf_encryption_and_scanned_pdf_detection_and_partial_mixed_pdf():
    client = make_authenticated_client("pdf_guards")

    # 1. Encrypted PDF rejected cleanly
    encrypted = _build_minimal_pdf([_pdf_table_page_stream()], encrypt_password="secret")
    enc_resp = client.post(
        "/api/reports/upload",
        files={"file": ("locked.pdf", encrypted, "application/pdf")},
    )
    assert enc_resp.status_code == 400
    assert "password-protected" in enc_resp.json()["detail"].lower()

    # 2. Pure scanned image PDF without OCR fails cleanly rather than inventing numbers
    scanned = _make_scanned_pdf_bytes()
    if not shutil.which("tesseract"):
        scan_resp = client.post(
            "/api/reports/upload",
            files={"file": ("scanned_only.pdf", scanned, "application/pdf")},
        )
        assert scan_resp.status_code == 422
        assert scan_resp.json()["detail"]["code"] == "scanned_pdf_no_ocr"

    # 3. Mixed PDF (Page 1 text + Page 2 scanned image) succeeds partially with transparent warning
    writer = PdfWriter()
    writer.append(io.BytesIO(_build_minimal_pdf([_pdf_table_page_stream()])))
    writer.append(io.BytesIO(scanned))
    mixed_buf = io.BytesIO()
    writer.write(mixed_buf)

    mixed_resp = client.post(
        "/api/reports/upload",
        files={"file": ("mixed_scan.pdf", mixed_buf.getvalue(), "application/pdf")},
    )
    assert mixed_resp.status_code == 200, mixed_resp.text
    mixed = mixed_resp.json()
    assert mixed["parameter_count"] >= 2
    if not shutil.which("tesseract"):
        assert mixed["document_structure"]["scanned_page_numbers"] == [2]
        assert any("scanned" in w.lower() for w in mixed["warnings"])


def test_security_spoofing_mime_traversal_and_isolation():
    client_a = make_authenticated_client("sec_a")
    client_b = make_authenticated_client("sec_b")

    # 1. Image MIME disguised as PDF or invalid signature rejected
    mime_spoof = client_a.post(
        "/api/reports/upload",
        files={"file": ("spoof.pdf", b"%PDF-1.4\n", "image/png")},
    )
    assert mime_spoof.status_code == 400

    # 2. DOCX archive renamed to .doc rejected cleanly
    docx_bytes = _make_docx_bytes(["Sample"], [["Parameter", "Value"], ["Hemoglobin", "12.0"]])
    renamed_doc = client_a.post(
        "/api/reports/upload",
        files={"file": ("renamed.doc", docx_bytes, "application/msword")},
    )
    assert renamed_doc.status_code == 400
    assert "compressed .docx" in renamed_doc.json()["detail"].lower()

    # 3. Binary null bytes disguised as .txt rejected
    binary_txt = client_a.post(
        "/api/reports/upload",
        files={"file": ("binary.txt", b"hello\x00world\x00binary", "text/plain")},
    )
    assert binary_txt.status_code == 400

    # 4. Path traversal inside ODT ZIP archive rejected
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w") as zf:
        zf.writestr("../evil.xml", "<bad/>")
        zf.writestr("content.xml", "<ok/>")
    evil_odt = client_a.post(
        "/api/reports/upload",
        files={
            "file": (
                "evil.odt",
                zbuf.getvalue(),
                "application/vnd.oasis.opendocument.text",
            )
        },
    )
    assert evil_odt.status_code == 400
    assert "invalid entry paths" in evil_odt.json()["detail"].lower()

    # 5. Oversized TXT rejected with 413
    huge = b"Hemoglobin: 12 g/dL\n" * ((MAX_UPLOAD_SIZE_BYTES // 19) + 10)
    huge_resp = client_a.post(
        "/api/reports/upload",
        files={"file": ("huge.txt", huge, "text/plain")},
    )
    assert huge_resp.status_code == 413

    # 6. Cross-user isolation on uploaded PDF
    pdf_bytes = _build_minimal_pdf([_pdf_table_page_stream()])
    up_a = client_a.post(
        "/api/reports/upload",
        files={"file": ("private_a.pdf", pdf_bytes, "application/pdf")},
    )
    assert up_a.status_code == 200
    rid_a = up_a.json()["report_id"]

    assert client_b.get(f"/api/reports/{rid_a}").status_code == 404
    assert client_b.delete(f"/api/reports/{rid_a}").status_code == 404

    # Deleting by owner also deletes the private .pdf file from disk
    del_a = client_a.delete(f"/api/reports/{rid_a}")
    assert del_a.status_code == 200
    me_a = client_a.get("/api/auth/me").json()
    assert not (PRIVATE_UPLOAD_DIR / me_a["id"] / f"{rid_a}.pdf").exists()


_EIGHTEEN_PANELS = [
    (
        "COMPLETE BLOOD COUNT (CBC)",
        [
            ["Hemoglobin", "13.4", "g/dL", "13.0–17.0", "NORMAL"],
            ["Total WBC Count", "8.1", "10^3/µL", "4.0–11.0", "NORMAL"],
            ["RBC Count", "4.65", "10^6/µL", "4.5–5.9", "NORMAL"],
            ["Hematocrit (PCV)", "40.2", "%", "40–50", "NORMAL"],
            ["MCV", "86.5", "fL", "80–100", "NORMAL"],
            ["MCH", "28.8", "pg", "27–33", "NORMAL"],
            ["Platelet Count", "235", "10^3/µL", "150–450", "NORMAL"],
        ],
    ),
    (
        "BIOCHEMISTRY",
        [
            ["Fasting Blood Glucose", "106", "mg/dL", "70–99", "HIGH"],
            ["Serum Creatinine", "1.0", "mg/dL", "0.7–1.3", "NORMAL"],
            ["Blood Urea", "30", "mg/dL", "15–40", "NORMAL"],
            ["ALT (SGPT)", "41", "U/L", "7–40", "HIGH"],
            ["AST (SGOT)", "33", "U/L", "10–40", "NORMAL"],
        ],
    ),
    (
        "LIPID PROFILE",
        [
            ["Total Cholesterol", "196", "mg/dL", "<200", "NORMAL"],
            ["HDL Cholesterol", "46", "mg/dL", ">=40", "NORMAL"],
            ["LDL Cholesterol", "121", "mg/dL", "<130", "NORMAL"],
            ["Triglycerides", "145", "mg/dL", "<150", "NORMAL"],
        ],
    ),
    (
        "THYROID PROFILE",
        [
            ["TSH", "3.2", "µIU/mL", "0.4–4.5", "NORMAL"],
            ["Free T4", "1.2", "ng/dL", "0.8–1.8", "NORMAL"],
        ],
    ),
]


def _assert_18_param_contract(client, resp_body: dict, expected_format: str) -> None:
    assert resp_body["source_format"] == expected_format
    assert resp_body["parameter_count"] == 18
    assert resp_body["complete_count"] == 18
    assert resp_body["partial_count"] == 0
    assert resp_body["ambiguous_count"] == 0
    assert resp_body["failed_count"] == 0

    fields = resp_body["metadata"]["fields"]
    assert fields.get("collection_date") == "15 January 2026"
    assert fields.get("report_date") == "16 January 2026"
    assert fields.get("specimen") == "EDTA blood and serum"

    params = resp_body["parameters"]
    assert len(params) == 18
    assert all(p.get("specimen_context") not in (None, "unknown") for p in params)

    high_params = [p for p in params if p.get("result_flag") == "HIGH"]
    assert {(p["parameter"], p["value"], p["unit"], p["reference_range"]) for p in high_params} == {
        ("Fasting Blood Glucose", "106", "mg/dL", "70–99"),
        ("ALT (SGPT)", "41", "U/L", "7–40"),
    }

    by_param = {p["parameter"]: p for p in params}
    assert (by_param["Hemoglobin"]["value"], by_param["Hemoglobin"]["unit"]) == ("13.4", "g/dL")
    assert (by_param["Total WBC Count"]["value"], by_param["Total WBC Count"]["unit"]) == ("8.1", "10^3/µL")
    assert (by_param["LDL Cholesterol"]["value"], by_param["LDL Cholesterol"]["unit"], by_param["LDL Cholesterol"]["reference_range"]) == ("121", "mg/dL", "<130")
    assert (by_param["HDL Cholesterol"]["value"], by_param["HDL Cholesterol"]["unit"]) == ("46", "mg/dL")
    assert (by_param["Free T4"]["value"], by_param["Free T4"]["unit"]) == ("1.2", "ng/dL")

    # Reload endpoint preserves file_size_bytes and extracted metadata
    reloaded = client.get(f"/api/reports/{resp_body['report_id']}")
    assert reloaded.status_code == 200
    reloaded_body = reloaded.json()
    assert reloaded_body["file_size_bytes"] and reloaded_body["file_size_bytes"] > 0
    assert reloaded_body["file_size_bytes"] == resp_body["file_size_bytes"]
    assert reloaded_body["metadata"]["fields"].get("collection_date") == "15 January 2026"
    assert reloaded_body["metadata"]["fields"].get("report_date") == "16 January 2026"

    xai_resp = client.get(f"/api/reports/{resp_body['report_id']}/xai")
    assert xai_resp.status_code == 200
    xai_body = xai_resp.json()
    overview = xai_body["report_overview_xai"]
    assert overview["above_range_count"] == 2
    assert overview["within_range_count"] == 16
    assert overview["below_range_count"] == 0

    ldl_xai = next(p for p in xai_body["parameters_xai"] if p["parameter"] == "LDL Cholesterol")
    assert ldl_xai["calculation"]["boundary_margin"] == "9"
    assert ldl_xai["calculation"]["boundary_margin_label"] == "9 mg/dL below < 130"
    assert ldl_xai["calculation"]["difference"] is None
    assert ldl_xai["calculation"]["percentage_deviation"] is None

    # Deterministic explanation must not withhold Total WBC Count when unit is 10^3/µL
    exp_resp = client.post(
        f"/api/reports/{resp_body['report_id']}/explain",
        json={"parameter": "Total WBC Count", "language": "en"},
    )
    assert exp_resp.status_code == 200
    exp_param = exp_resp.json()["explanation"]["parameters"][0]
    assert exp_param["medical_education"]["specimen_context"] == "blood"
    assert "withheld" not in exp_param["what_it_measures"].lower()


def test_18_parameter_regression_across_wrapped_txt_inline_rtf_pipe_odt_docx_and_doc():
    client = make_authenticated_client("regression_18")

    # 1. Line-wrapped & concatenated TXT
    txt_sections = [
        (
            "SAMPLE DIAGNOSTIC LABORATORY SYNTHETIC MEDICAL REPORT — SOFTWARE TESTING\n"
            "ONLY Patient: TEST PATIENT B-205 (FICTIONAL) | Patient ID: SYN-2026-205\n"
            "Age/Sex: 41 years / Male (synthetic) | Report ID: HERM-MULTI-TEST-001\n"
            "Collection date: 15 January 2026 | Report date: 16 January 2026\n"
            "Specimen: EDTA blood and serum"
        )
    ]
    for title, rows in _EIGHTEEN_PANELS:
        flat_rows = " ".join(" | ".join(r) for r in rows)
        joined = f"{title} Parameter | Result | Unit | Reference interval | Flag {flat_rows}"
        # Hard-wrap at 70 chars to reproduce real wrapped TXT exports
        words = joined.split(" ")
        wrapped_lines, cur = [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 70:
                wrapped_lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        if cur:
            wrapped_lines.append(cur)
        txt_sections.append("\n".join(wrapped_lines))
    txt_bytes = "\n\n".join(txt_sections).encode("utf-8")

    txt_up = client.post(
        "/api/reports/upload",
        files={"file": ("regression18.txt", txt_bytes, "text/plain")},
    )
    assert txt_up.status_code == 200, txt_up.text
    _assert_18_param_contract(client, txt_up.json(), "txt")

    # 2. Inline flattened RTF with \u8211- / \u181 ?L escapes
    def _rtf_esc(s: str) -> str:
        return s.replace("—", r"\u8212-").replace("–", r"\u8211-").replace("µ", r"\u181 ?")

    rtf_blocks = [
        r"{\pard SAMPLE DIAGNOSTIC LABORATORY \u8212- SYNTHETIC ONLY "
        r"Patient: TEST PATIENT B-205 (FICTIONAL) | Patient ID: SYN-2026-205 "
        r"Age/Sex: 41 years / Male (synthetic) | Report ID: HERM-MULTI-TEST-001 "
        r"Collection date: 15 January 2026 | Report date: 16 January 2026 Specimen: EDTA blood and serum\par}"
    ]
    for title, rows in _EIGHTEEN_PANELS:
        flat_rows = _rtf_esc(" ".join(" | ".join(r) for r in rows))
        rtf_blocks.append(
            f"{{\\pard {title} Parameter | Result | Unit | Reference interval | Flag {flat_rows}\\par}}"
        )
    rtf_bytes = (r"{\rtf1\ansi\deff0" + "\n".join(rtf_blocks) + "}").encode("ascii")

    rtf_up = client.post(
        "/api/reports/upload",
        files={"file": ("regression18.rtf", rtf_bytes, "application/rtf")},
    )
    assert rtf_up.status_code == 200, rtf_up.text
    _assert_18_param_contract(client, rtf_up.json(), "rtf")

    # 3. ODT containing pipe-delimited <text:p> and <text:h> elements (no <table:table>)
    def _xml_esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    odt_elems = [
        "<text:h>SAMPLE DIAGNOSTIC LABORATORY</text:h>",
        "<text:p>Patient: TEST PATIENT B-205 (FICTIONAL) | Patient ID: SYN-2026-205</text:p>",
        "<text:p>Age/Sex: 41 years / Male (synthetic) | Report ID: HERM-MULTI-TEST-001</text:p>",
        "<text:p>Collection date: 15 January 2026 | Report date: 16 January 2026</text:p>",
        "<text:p>Specimen: EDTA blood and serum</text:p>",
    ]
    for title, rows in _EIGHTEEN_PANELS:
        odt_elems.append(f"<text:h>{_xml_esc(title)}</text:h>")
        odt_elems.append("<text:p>Parameter | Result | Unit | Reference interval | Flag</text:p>")
        for r_idx, row in enumerate(rows):
            tag = "text:h" if r_idx == 3 else "text:p"
            odt_elems.append(f"<{tag}>{_xml_esc(' | '.join(row))}</{tag}>")

    odt_content_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">'
        "<office:body><office:text>"
        + "".join(odt_elems)
        + "</office:text></office:body></office:document-content>"
    )
    odt_buf = io.BytesIO()
    with zipfile.ZipFile(odt_buf, "w") as zf:
        zf.writestr("mimetype", "application/vnd.oasis.opendocument.text")
        zf.writestr("content.xml", odt_content_xml)

    odt_up = client.post(
        "/api/reports/upload",
        files={
            "file": (
                "regression18.odt",
                odt_buf.getvalue(),
                "application/vnd.oasis.opendocument.text",
            )
        },
    )
    assert odt_up.status_code == 200, odt_up.text
    _assert_18_param_contract(client, odt_up.json(), "odt")

    # 4. DOCX (and legacy DOC when textutil/soffice converter is installed)
    doc = Document()
    doc.add_paragraph("SAMPLE DIAGNOSTIC LABORATORY")
    doc.add_paragraph("Patient: TEST PATIENT B-205 (FICTIONAL) | Patient ID: SYN-2026-205")
    doc.add_paragraph("Age/Sex: 41 years / Male (synthetic) | Report ID: HERM-MULTI-TEST-001")
    doc.add_paragraph("Collection date: 15 January 2026 | Report date: 16 January 2026")
    doc.add_paragraph("Specimen: EDTA blood and serum")
    for title, rows in _EIGHTEEN_PANELS:
        doc.add_paragraph(title)
        hdr = ["Parameter", "Result", "Unit", "Reference interval", "Flag"]
        tbl = doc.add_table(rows=len(rows) + 1, cols=5)
        for c_idx, h_val in enumerate(hdr):
            tbl.cell(0, c_idx).text = h_val
        for r_idx, r_vals in enumerate(rows, start=1):
            for c_idx, val in enumerate(r_vals):
                tbl.cell(r_idx, c_idx).text = val
    docx_buf = io.BytesIO()
    doc.save(docx_buf)
    docx_bytes = docx_buf.getvalue()

    docx_up = client.post(
        "/api/reports/upload",
        files={"file": ("regression18.docx", docx_bytes, DOCX_MIME)},
    )
    assert docx_up.status_code == 200, docx_up.text
    _assert_18_param_contract(client, docx_up.json(), "docx")

    converter = shutil.which("/usr/bin/textutil") or shutil.which("textutil") or shutil.which("soffice")
    if converter:
        with tempfile.TemporaryDirectory() as tmpdir:
            src_docx = Path(tmpdir) / "regression18.docx"
            src_docx.write_bytes(docx_bytes)
            out_doc = Path(tmpdir) / "regression18.doc"
            if converter.endswith("textutil"):
                subprocess.run(
                    [converter, "-convert", "doc", "-output", str(out_doc), str(src_docx)],
                    check=True,
                )
            else:
                subprocess.run(
                    [converter, "--headless", "--convert-to", "doc", "--outdir", tmpdir, str(src_docx)],
                    check=True,
                )
            if out_doc.is_file():
                doc_up = client.post(
                    "/api/reports/upload",
                    files={"file": ("regression18.doc", out_doc.read_bytes(), "application/msword")},
                )
                assert doc_up.status_code == 200, doc_up.text
                _assert_18_param_contract(client, doc_up.json(), "doc")

    # 5. Multi-page PDF with 4 ruled tables (all 18 parameters + metadata)
    def _pdf_safe(txt: str) -> str:
        return (
            txt.replace("–", "-")
            .replace("µ", "u")
            .replace("(", "\\(")
            .replace(")", "\\)")
        )

    def _draw_pdf_table(start_y: int, heading: str, rows_data: list[list[str]]) -> str:
        cmds = [f"BT /F1 10 Tf 40 {start_y} Td ({_pdf_safe(heading)}) Tj ET"]
        tbl_rows = [["Parameter", "Result", "Unit", "Reference interval", "Flag"]] + rows_data
        xs = [40, 210, 280, 355, 485, 565]
        row_h = 20
        top_y = start_y - 10
        ys = [top_y - r * row_h for r in range(len(tbl_rows) + 1)]
        for y in ys:
            cmds.append(f"0.5 w {xs[0]} {y} m {xs[-1]} {y} l S")
        for x in xs:
            cmds.append(f"0.5 w {x} {ys[0]} m {x} {ys[-1]} l S")
        for r_i, row_vals in enumerate(tbl_rows):
            ty = ys[r_i] - 14
            for c_i, cell in enumerate(row_vals):
                cmds.append(f"BT /F1 8.5 Tf {xs[c_i] + 4} {ty} Td ({_pdf_safe(cell)}) Tj ET")
        return "\n".join(cmds)

    page1_cmds = [
        "BT /F1 11 Tf 40 755 Td (SAMPLE DIAGNOSTIC LABORATORY) Tj ET",
        "BT /F1 9 Tf 40 738 Td (Collection date: 15 January 2026 | Report date: 16 January 2026) Tj ET",
        "BT /F1 9 Tf 40 723 Td (Specimen: EDTA blood and serum) Tj ET",
        _draw_pdf_table(695, _EIGHTEEN_PANELS[0][0], _EIGHTEEN_PANELS[0][1]),
        _draw_pdf_table(475, _EIGHTEEN_PANELS[1][0], _EIGHTEEN_PANELS[1][1]),
    ]
    page2_cmds = [
        _draw_pdf_table(740, _EIGHTEEN_PANELS[2][0], _EIGHTEEN_PANELS[2][1]),
        _draw_pdf_table(560, _EIGHTEEN_PANELS[3][0], _EIGHTEEN_PANELS[3][1]),
    ]
    pdf_bytes_18 = _build_minimal_pdf(["\n".join(page1_cmds), "\n".join(page2_cmds)])
    pdf_up = client.post(
        "/api/reports/upload",
        files={"file": ("regression18.pdf", pdf_bytes_18, "application/pdf")},
    )
    assert pdf_up.status_code == 200, pdf_up.text
    pdf_body = pdf_up.json()
    assert pdf_body["document_structure"]["page_count"] == 2
    assert pdf_body["parameter_count"] == 18
    assert pdf_body["complete_count"] == 18
    assert pdf_body["metadata"]["fields"].get("collection_date") == "15 January 2026"
    assert pdf_body["metadata"]["fields"].get("report_date") == "16 January 2026"
    assert pdf_body["metadata"]["fields"].get("specimen") == "EDTA blood and serum"
    assert all(p.get("specimen_context") == "blood" for p in pdf_body["parameters"])
    high_pdf = [p for p in pdf_body["parameters"] if p.get("result_flag") == "HIGH"]
    assert {(p["parameter"], p["value"]) for p in high_pdf} == {
        ("Fasting Blood Glucose", "106"),
        ("ALT (SGPT)", "41"),
    }
