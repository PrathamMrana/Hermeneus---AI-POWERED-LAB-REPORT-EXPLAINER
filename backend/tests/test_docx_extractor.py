"""Unit tests for structure-preserving DOCX extraction service."""

import io
from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls
import pytest

from app.services.docx_extractor import InvalidDocxError, extract_docx_content


def _build_docx_bytes(
    paragraphs: list[str],
    table_rows: list[list[str]] | None = None,
    header_text: str | None = None,
) -> bytes:
    doc = Document()
    if header_text:
        doc.sections[0].header.paragraphs[0].text = header_text
    for p in paragraphs:
        doc.add_paragraph(p)
    if table_rows:
        table = doc.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        for r_idx, row in enumerate(table_rows):
            for c_idx, val in enumerate(row):
                table.cell(r_idx, c_idx).text = val
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_extracts_paragraphs_tables_and_headers_in_order():
    payload = _build_docx_bytes(
        paragraphs=["Synthetic Report Intro", "Closing Note"],
        table_rows=[
            ["Parameter Name", "Observed Value", "Unit", "Reference Range"],
            ["Sample Test A", "10.0", "unit/L", "8.0 - 12.0"],
        ],
        header_text="Report ID: RPT-101",
    )
    extracted = extract_docx_content(payload)
    assert [p.raw_text for p in extracted.paragraphs] == [
        "Synthetic Report Intro",
        "Closing Note",
    ]
    assert len(extracted.tables) == 1
    assert len(extracted.headers_footers) == 1
    assert "Report ID: RPT-101" in extracted.extracted_text
    assert "Sample Test A | 10.0 | unit/L | 8.0 - 12.0" in extracted.extracted_text


def test_detects_nested_tables():
    doc = Document()
    outer = doc.add_table(rows=1, cols=1)
    cell = outer.cell(0, 0)
    inner = cell.add_table(rows=2, cols=2)
    inner.cell(0, 0).text = "Parameter"
    inner.cell(0, 1).text = "Value"
    inner.cell(1, 0).text = "Sample Nested Marker"
    inner.cell(1, 1).text = "7.5 mg/dL"
    buf = io.BytesIO()
    doc.save(buf)

    extracted = extract_docx_content(buf.getvalue())
    assert extracted.nested_table_count == 1
    assert any(t.is_nested for t in extracted.tables)


def test_detects_unsupported_text_boxes():
    doc = Document()
    p = doc.add_paragraph("Regular line")
    txbx = parse_xml(
        f'<w:txbxContent {nsdecls("w")}><w:p><w:r><w:t>Boxed Value</w:t></w:r></w:p></w:txbxContent>'
    )
    r = OxmlElement("w:r")
    r.append(txbx)
    p._p.append(r)
    buf = io.BytesIO()
    doc.save(buf)

    extracted = extract_docx_content(buf.getvalue())
    assert extracted.has_text_boxes is True
    assert extracted.text_box_count == 1
    assert any("text box" in w.lower() for w in extracted.unsupported_content_warnings)
    assert [p.raw_text for p in extracted.paragraphs] == ["Regular line", "Boxed Value"]


def test_rejects_empty_bytes():
    with pytest.raises(InvalidDocxError, match="empty"):
        extract_docx_content(b"")


def test_rejects_non_docx_bytes():
    with pytest.raises(InvalidDocxError, match="Invalid DOCX"):
        extract_docx_content(b"%PDF-1.7 fake pdf content")
