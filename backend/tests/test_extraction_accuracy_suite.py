"""Comprehensive 20-case synthetic DOCX extraction accuracy benchmark suite."""

from dataclasses import dataclass
import io
import zipfile
from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

from tests.conftest import make_authenticated_client

client = make_authenticated_client("acc20")
DOCX_MIME = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


def _doc_to_bytes(doc: Document) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _add_table(doc: Document, rows: list[list[str]]):
    tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            tbl.cell(r_idx, c_idx).text = val
    return tbl


@dataclass(slots=True)
class ExpectedParam:
    parameter: str
    value: str | None
    unit: str | None
    reference_range: str | None


def _build_all_20_cases():
    cases = []

    # 1. Table-only report
    d1 = Document()
    _add_table(
        d1,
        [
            ["Investigation", "Observed Value", "Units", "Normal Range"],
            ["Sample Test A", "12.4", "g/dL", "11.5 - 15.5"],
            ["Sample Test B", "5.1", "x10^3/uL", "4.0 - 10.0"],
        ],
    )
    cases.append((
        "01_table_only",
        _doc_to_bytes(d1),
        [
            ExpectedParam("Sample Test A", "12.4", "g/dL", "11.5 - 15.5"),
            ExpectedParam("Sample Test B", "5.1", "x10^3/uL", "4.0 - 10.0"),
        ],
    ))

    # 2. Paragraph-only report (inline + sentence)
    d2 = Document()
    d2.add_paragraph("Sample Metric Alpha: 95 mg/dL (Reference Range: 70 - 99)")
    d2.add_paragraph(
        "Sample Metric Beta was measured at 1.1 mg/dL with a laboratory reference range of 0.7 - 1.3."
    )
    cases.append((
        "02_paragraph_only",
        _doc_to_bytes(d2),
        [
            ExpectedParam("Sample Metric Alpha", "95", "mg/dL", "70 - 99"),
            ExpectedParam("Sample Metric Beta", "1.1", "mg/dL", "0.7 - 1.3"),
        ],
    ))

    # 3. Mixed paragraph and table report
    d3 = Document()
    _add_table(
        d3,
        [
            ["Test Name", "Result", "Unit", "Reference Interval"],
            ["Sample Lipid A", "180", "mg/dL", "< 200"],
        ],
    )
    d3.add_paragraph("Sample Electrolyte B: 140 mmol/L [135 - 145]")
    cases.append((
        "03_mixed_layout",
        _doc_to_bytes(d3),
        [
            ExpectedParam("Sample Lipid A", "180", "mg/dL", "< 200"),
            ExpectedParam("Sample Electrolyte B", "140", "mmol/L", "135 - 145"),
        ],
    ))

    # 4. Multiple tables with different headers
    d4 = Document()
    _add_table(
        d4,
        [
            ["Parameter", "Result", "Unit", "Bio. Ref. Interval"],
            ["Sample Panel 1A", "4.5", "million/uL", "4.2 - 5.4"],
        ],
    )
    _add_table(
        d4,
        [
            ["Analyte", "Observed", "UOM", "Expected Range"],
            ["Sample Panel 2B", "32", "U/L", "10 - 40"],
        ],
    )
    cases.append((
        "04_multiple_tables_varied_headers",
        _doc_to_bytes(d4),
        [
            ExpectedParam("Sample Panel 1A", "4.5", "million/uL", "4.2 - 5.4"),
            ExpectedParam("Sample Panel 2B", "32", "U/L", "10 - 40"),
        ],
    ))

    # 5. Table without header row
    d5 = Document()
    _add_table(
        d5,
        [
            ["Sample Headerless X", "11.2", "g/dL", "10.0 - 14.0"],
            ["Sample Headerless Y", "88", "mg/dL", "70 - 100"],
        ],
    )
    cases.append((
        "05_headerless_table",
        _doc_to_bytes(d5),
        [
            ExpectedParam("Sample Headerless X", "11.2", "g/dL", "10.0 - 14.0"),
            ExpectedParam("Sample Headerless Y", "88", "mg/dL", "70 - 100"),
        ],
    ))

    # 6. Merged-cell table (merged section banner row)
    d6 = Document()
    t6 = _add_table(
        d6,
        [
            ["HEMATOLOGY", "", "", ""],
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Sample Merged Test", "42", "%", "36 - 48"],
        ],
    )
    t6.cell(0, 0).merge(t6.cell(0, 3))
    cases.append((
        "06_merged_cell_table",
        _doc_to_bytes(d6),
        [ExpectedParam("Sample Merged Test", "42", "%", "36 - 48")],
    ))

    # 7. Parameter spread across multiple lines
    d7 = Document()
    d7.add_paragraph("Sample Multiline Glucose\nResult: 92 mg/dL\nReference Interval: 70-99 mg/dL")
    cases.append((
        "07_multiline_parameter",
        _doc_to_bytes(d7),
        [ExpectedParam("Sample Multiline Glucose", "92", "mg/dL", "70-99 mg/dL")],
    ))

    # 8. Reference range on a separate line
    d8 = Document()
    d8.add_paragraph("Sample Separate Line TSH: 2.4 uIU/mL")
    d8.add_paragraph("Reference Range: 0.4 - 4.0")
    cases.append((
        "08_separate_line_range",
        _doc_to_bytes(d8),
        [ExpectedParam("Sample Separate Line TSH", "2.4", "uIU/mL", "0.4 - 4.0")],
    ))

    # 9. Missing value
    d9 = Document()
    _add_table(
        d9,
        [
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Sample Missing Val", "(pending)", "mg/dL", "10 - 20"],
        ],
    )
    cases.append((
        "09_missing_value",
        _doc_to_bytes(d9),
        [ExpectedParam("Sample Missing Val", None, "mg/dL", "10 - 20")],
    ))

    # 10. Missing unit
    d10 = Document()
    _add_table(
        d10,
        [
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Sample Missing Unit", "1.015", "", "1.005 - 1.030"],
        ],
    )
    cases.append((
        "10_missing_unit",
        _doc_to_bytes(d10),
        [ExpectedParam("Sample Missing Unit", "1.015", None, "1.005 - 1.030")],
    ))

    # 11. Missing reference range
    d11 = Document()
    _add_table(
        d11,
        [
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Sample Missing Range", "7.4", "pH", "Not listed"],
        ],
    )
    cases.append((
        "11_missing_reference_range",
        _doc_to_bytes(d11),
        [ExpectedParam("Sample Missing Range", "7.4", "pH", None)],
    ))

    # 12. Qualitative results
    d12 = Document()
    _add_table(
        d12,
        [
            ["Parameter", "Result", "Unit", "Reference Range"],
            ["Sample Qualitative Screen", "Negative", "-", "Negative"],
            ["Sample Antibody Marker", "Non-reactive", "", "Non-reactive"],
        ],
    )
    cases.append((
        "12_qualitative_results",
        _doc_to_bytes(d12),
        [
            ExpectedParam("Sample Qualitative Screen", "Negative", None, "Negative"),
            ExpectedParam("Sample Antibody Marker", "Non-reactive", None, "Non-reactive"),
        ],
    ))

    # 13. Duplicate parameters (identical consolidated + conflicting flagged)
    d13 = Document()
    _add_table(
        d13,
        [
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Sample Repeat Same", "14.0", "g/dL", "12.0 - 16.0"],
            ["Sample Conflict Dup", "5.0", "mg/dL", "3.0 - 6.0"],
        ],
    )
    d13.add_paragraph("Sample Repeat Same: 14.0 g/dL (12.0 - 16.0)")
    d13.add_paragraph("Sample Conflict Dup: 8.2 mg/dL (3.0 - 6.0)")
    cases.append((
        "13_duplicate_parameters",
        _doc_to_bytes(d13),
        [
            ExpectedParam("Sample Repeat Same", "14.0", "g/dL", "12.0 - 16.0"),
            ExpectedParam("Sample Conflict Dup", "5.0", "mg/dL", "3.0 - 6.0"),
            ExpectedParam("Sample Conflict Dup", "8.2", "mg/dL", "3.0 - 6.0"),
        ],
    ))

    # 14. Metadata mixed with parameter information
    d14 = Document()
    _add_table(
        d14,
        [
            ["Patient Name", "Alex Test", "Report ID", "RPT-9910"],
            ["Collection Date", "2026-12-01", "Sample ID", "SMP-220"],
            ["Doctor Name", "Dr. Synthetic", "Report Status", "Final"],
        ],
    )
    d14.add_paragraph("Laboratory Name: Central Synthetic Lab")
    _add_table(
        d14,
        [
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Sample Clean Marker", "21.5", "ng/mL", "10.0 - 30.0"],
        ],
    )
    cases.append((
        "14_metadata_separation",
        _doc_to_bytes(d14),
        [ExpectedParam("Sample Clean Marker", "21.5", "ng/mL", "10.0 - 30.0")],
    ))

    # 15. Multi-section report
    d15 = Document()
    d15.add_paragraph("Section 1 Marker: 15.0 unit/L (10.0 - 20.0)")
    d15.add_section()
    d15.add_paragraph("Section 2 Marker: 25.0 unit/L (20.0 - 30.0)")
    cases.append((
        "15_multi_section",
        _doc_to_bytes(d15),
        [
            ExpectedParam("Section 1 Marker", "15.0", "unit/L", "10.0 - 20.0"),
            ExpectedParam("Section 2 Marker", "25.0", "unit/L", "20.0 - 30.0"),
        ],
    ))

    # 16. Multiple pages with repeated headers
    d16 = Document()
    d16.sections[0].header.paragraphs[0].text = "Report ID: RPT-MP-01 | Laboratory: Synthetic Diagnostics"
    d16.sections[0].footer.paragraphs[0].text = "Page 1"
    _add_table(
        d16,
        [
            ["Parameter", "Value", "Unit", "Reference Range"],
            ["Page 1 Marker", "6.2", "mmol/L", "4.0 - 7.0"],
            ["Parameter", "Value", "Unit", "Reference Range"],  # repeated header on page 2
            ["Page 2 Marker", "138", "mEq/L", "135 - 145"],
        ],
    )
    cases.append((
        "16_multipage_repeated_headers",
        _doc_to_bytes(d16),
        [
            ExpectedParam("Page 1 Marker", "6.2", "mmol/L", "4.0 - 7.0"),
            ExpectedParam("Page 2 Marker", "138", "mEq/L", "135 - 145"),
        ],
    ))

    # 17. Irregular spacing and line breaks
    d17 = Document()
    _add_table(
        d17,
        [
            ["  Parameter   Name ", "\tObserved\u00a0Value ", "  Unit ", " Reference   Range "],
            ["  Sample\u00a0Irregular  Test ", "  45.5\t ", "  U/L  ", "  15.0  -  50.0  "],
        ],
    )
    cases.append((
        "17_irregular_spacing",
        _doc_to_bytes(d17),
        [ExpectedParam("Sample Irregular Test", "45.5", "U/L", "15.0 - 50.0")],
    ))

    return cases


def test_17_extractable_synthetic_cases_and_measure_accuracy():
    cases = _build_all_20_cases()
    total_expected = 0
    matched_params = 0
    matched_values = 0
    matched_units = 0
    matched_ranges = 0

    for case_name, payload, expected_list in cases:
        resp = client.post(
            "/api/reports/upload",
            files={"file": (f"{case_name}.docx", payload, DOCX_MIME)},
        )
        assert resp.status_code == 200, f"{case_name} failed HTTP 200"
        body = resp.json()
        actual = body["parameters"]

        assert len(actual) == len(expected_list), (
            f"{case_name}: expected {len(expected_list)} params, got {len(actual)}: {actual}"
        )

        # Case-specific behavioral assertions
        if case_name == "09_missing_value":
            assert actual[0]["extraction_status"] == "partial"
        if case_name == "13_duplicate_parameters":
            assert body["ambiguous_count"] == 2
            assert any("conflicting" in w.lower() or "duplicate" in w.lower() for w in body["warnings"])
        if case_name == "14_metadata_separation":
            fields = body["metadata"]["fields"]
            assert fields["report_id"] == "RPT-9910"
            assert fields["patient_name"] == "Alex Test"
            assert fields["collection_date"] == "2026-12-01"
            assert fields["laboratory_name"] == "Central Synthetic Lab"
        if case_name == "15_multi_section":
            assert body["document_structure"]["section_count"] == 2
        if case_name == "16_multipage_repeated_headers":
            assert body["document_structure"]["header_count"] >= 1
            assert body["document_structure"]["footer_count"] >= 1
            assert body["metadata"]["fields"]["report_id"] == "RPT-MP-01"

        for exp, act in zip(expected_list, actual):
            total_expected += 1
            if act["parameter"] == exp.parameter:
                matched_params += 1
            if act["value"] == exp.value:
                matched_values += 1
            if act["unit"] == exp.unit:
                matched_units += 1
            if act["reference_range"] == exp.reference_range:
                matched_ranges += 1

    assert total_expected == 27
    assert matched_params == total_expected
    assert matched_values == total_expected
    assert matched_units == total_expected
    assert matched_ranges == total_expected


def test_case_18_empty_docx_document():
    # Empty 0-byte upload -> HTTP 400
    resp_zero = client.post(
        "/api/reports/upload",
        files={"file": ("zero.docx", b"", DOCX_MIME)},
    )
    assert resp_zero.status_code == 400

    # Valid DOCX with no readable text -> HTTP 200 with 0 params and explicit warning
    doc = Document()
    resp_blank = client.post(
        "/api/reports/upload",
        files={"file": ("blank.docx", _doc_to_bytes(doc), DOCX_MIME)},
    )
    assert resp_blank.status_code == 200
    body = resp_blank.json()
    assert body["parameter_count"] == 0
    assert any("no readable" in w.lower() for w in body["warnings"])


def test_case_19_corrupted_docx():
    # Truncated/corrupted ZIP bytes
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types></Types>")
        zf.writestr("word/document.xml", "<w:document><broken")
    raw = buf.getvalue()
    truncated = raw[:-25]

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("corrupted.docx", truncated, DOCX_MIME)},
    )
    assert resp.status_code == 400
    assert "corrupted" in resp.json()["detail"].lower() or "invalid" in resp.json()["detail"].lower()


def test_case_20_unsupported_elements_warning():
    doc = Document()
    p = doc.add_paragraph("Regular Parameter: 5.5 mg/dL (4.0 - 7.0)")
    txbx = parse_xml(
        f'<w:txbxContent {nsdecls("w")}><w:p><w:r><w:t>Hidden Box Param: 9.9 mg/dL</w:t></w:r></w:p></w:txbxContent>'
    )
    r = OxmlElement("w:r")
    r.append(txbx)
    p._p.append(r)

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("unsupported_textbox.docx", _doc_to_bytes(doc), DOCX_MIME)},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["document_structure"]["has_text_boxes"] is True
    assert body["document_structure"]["text_box_count"] == 1
    assert any("text box" in w.lower() for w in body["unsupported_content_warnings"])
    assert body["parameter_count"] == 2
    assert body["parameters"][0]["parameter"] == "Regular Parameter"
    assert body["parameters"][1]["parameter"] == "Hidden Box Param"
    assert body["parameters"][1]["source_type"] == "textbox"
