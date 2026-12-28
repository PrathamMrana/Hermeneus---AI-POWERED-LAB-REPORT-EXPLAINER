"""Regression tests for TXT pipe-delimited laboratory table extraction and equivalence with DOCX."""

import io
from docx import Document

from app.services.document_extractor import _extract_txt_adapter, extract_document_by_format
from app.services.parameter_parser import parse_extracted_report


def _parse_txt(text: str):
    extracted = _extract_txt_adapter(text.encode("utf-8"))
    return parse_extracted_report(extracted.document_data)


def _make_docx_bytes(rows: list[tuple[str, str, str, str, str]]) -> bytes:
    doc = Document()
    doc.add_paragraph("Patient Name: Synthetic E2E Test Patient")
    doc.add_paragraph("Report Date: 2026-12-23")
    doc.add_paragraph("Specimen: EDTA blood and serum")
    table = doc.add_table(rows=1, cols=5)
    for i, h in enumerate(["Test Name", "Result", "Unit", "Reference Range", "Flag"]):
        table.rows[0].cells[i].text = h
    for r in rows:
        cells = table.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = v
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


_UNCOMMON_19_ROWS: list[tuple[str, str, str, str, str]] = [
    ("RDW", "15.8", "%", "11.5-14.5", "HIGH"),
    ("ESR", "28", "mm/hr", "0-20", "HIGH"),
    ("HbA1c", "6.1", "%", "4.0-5.6", "HIGH"),
    ("Vitamin D (25-OH)", "18.5", "ng/mL", "30-100", "LOW"),
    ("Vitamin B12", "240", "pg/mL", "200-900", ""),
    ("Folate", "8.2", "ng/mL", "3.0-17.0", ""),
    ("C-Reactive Protein (CRP)", "12.4", "mg/L", "0-5", "HIGH"),
    ("Ferritin", "22", "ng/mL", "30-300", "LOW"),
    ("Serum Iron", "45", "µg/dL", "60-170", "LOW"),
    ("TIBC", "430", "µg/dL", "240-450", ""),
    ("Prothrombin Time (PT)", "12.4", "sec", "11.0-13.5", ""),
    ("INR", "1.1", "", "0.8-1.2", ""),
    ("aPTT", "29.0", "sec", "25-35", ""),
    ("Sodium", "138", "mmol/L", "135-145", ""),
    ("Potassium", "4.2", "mEq/L", "3.5-5.0", ""),
    ("Uric Acid", "7.9", "mg/dL", "3.5-7.2", "HIGH"),
    ("GGT", "24", "U/L", "9-48", ""),
    ("Alkaline Phosphatase (ALP)", "92", "U/L", "44-147", ""),
    ("Total Bilirubin", "0.7", "mg/dL", "0.1-1.2", ""),
]


def test_txt_pipe_table_with_empty_trailing_columns_matches_docx():
    txt_lines = [
        "SYNTHETIC MEDICAL LABORATORY REPORT — FOR TESTING ONLY",
        "Patient Name: Synthetic E2E Test Patient",
        "Report Date: 2026-12-23",
        "Specimen: EDTA blood and serum",
        "",
        "Parameter | Result | Unit | Reference Range | Flag",
    ]
    for p, v, u, r, f in _UNCOMMON_19_ROWS:
        txt_lines.append(f"{p} | {v} | {u} | {r} | {f}")
    txt_text = "\n".join(txt_lines)

    txt_report = _parse_txt(txt_text)
    docx_extracted = extract_document_by_format(_make_docx_bytes(_UNCOMMON_19_ROWS), ".docx")
    docx_report = parse_extracted_report(docx_extracted.document_data)

    assert txt_report.report_type in {"laboratory_parameters", "mixed_report"}
    assert len(txt_report.parameters) == 19
    assert len(docx_report.parameters) == 19

    txt_summary = [
        (p.parameter, p.value, p.unit, p.reference_range, p.result_flag)
        for p in txt_report.parameters
    ]
    docx_summary = [
        (p.parameter, p.value, p.unit, p.reference_range, p.result_flag)
        for p in docx_report.parameters
    ]
    assert txt_summary == docx_summary


def test_txt_header_synonyms_and_markdown_separator():
    cases = [
        "Test Name | Value | Unit | Normal Range | Status\nHemoglobin | 13.4 | g/dL | 13.0-17.0 | NORMAL\nGlucose | 106 | mg/dL | 70-99 | HIGH",
        "| Investigation | Result | Unit | Reference Range | Flag |\n| --- | --- | --- | --- | --- |\n| Hemoglobin | 13.4 | g/dL | 13.0-17.0 | |\n| Glucose | 106 | mg/dL | 70-99 | HIGH |",
    ]
    for text in cases:
        report = _parse_txt(text)
        assert report.report_type in {"laboratory_parameters", "mixed_report"}
        assert len(report.parameters) == 2
        assert report.parameters[0].parameter == "Hemoglobin"
        assert report.parameters[0].value == "13.4"
        assert report.parameters[1].result_flag == "HIGH"


def test_txt_mixed_narrative_and_table_no_false_narrative_parameters():
    text = (
        "CLINICAL SUMMARY\n"
        "The patient reported mild fatigue over the past week. Findings are reviewed with the physician.\n"
        "\n"
        "Parameter | Result | Unit | Reference Range | Flag\n"
        "Hemoglobin | 12.1 | g/dL | 12.0-15.5 |\n"
        "Ferritin | 18 | ng/mL | 30-300 | LOW\n"
        "\n"
        "Note: Interpret iron studies in clinical context."
    )
    extracted = _extract_txt_adapter(text.encode("utf-8"))
    report = parse_extracted_report(extracted.document_data)
    assert report.report_type in {"laboratory_parameters", "mixed_report"}
    assert [p.parameter for p in report.parameters] == ["Hemoglobin", "Ferritin"]
    assert report.parameters[1].result_flag == "LOW"
    assert any("Interpret iron studies in clinical context." in p.raw_text for p in extracted.document_data.paragraphs)


def test_txt_multiline_wrapped_row_and_missing_optional_columns():
    text = (
        "Parameter | Result | Unit | Reference Range\n"
        "Vitamin D (25-OH) | 18.5 | ng/mL | 30-100\n"
        "(insufficient range note)\n"
        "Vitamin B12 | 240 | pg/mL | 200-900\n"
    )
    report = _parse_txt(text)
    assert report.report_type in {"laboratory_parameters", "mixed_report"}
    assert len(report.parameters) == 2
    assert report.parameters[0].value == "18.5"
    assert "30-100" in (report.parameters[0].reference_range or "")
    assert report.parameters[1].value == "240"


def test_txt_arbitrary_pipes_in_prose_not_classified_as_lab_table():
    text = (
        "DISCHARGE NOTE\n"
        "Patient instruction: Call clinic | Emergency room if fever develops.\n"
        "Follow-up scheduled with Dr. Rao | Room 204 next Tuesday.\n"
    )
    extracted = _extract_txt_adapter(text.encode("utf-8"))
    report = parse_extracted_report(extracted.document_data)
    # Must NOT extract fabricated numeric parameters from prose with pipe separators
    assert len(report.parameters) == 0
