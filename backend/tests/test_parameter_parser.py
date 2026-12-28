"""Unit tests for upgraded layout-aware parameter parser and validation."""

import io
from docx import Document

from app.services.docx_extractor import extract_docx_content
from app.schemas.report import SourceLocation
from app.services.extraction_models import CandidateRecord
from app.services.parameter_parser import parse_extracted_report
from app.services.record_reconciler import reconcile_records


def _parse_doc(doc: Document):
    buf = io.BytesIO()
    doc.save(buf)
    extracted = extract_docx_content(buf.getvalue())
    return parse_extracted_report(extracted)


def test_separates_report_id_and_metadata_from_parameters():
    doc = Document()
    doc.add_paragraph("Report ID: RPT-2026-8841")
    doc.add_paragraph("Patient Name: Test Subject")
    doc.add_paragraph("Collection Date: 2026-12-01")
    tbl = doc.add_table(rows=3, cols=4)
    rows = [
        ["Parameter", "Result", "Unit", "Biological Reference Interval"],
        ["Hemoglobin", "13.5", "g/dL", "12.0 - 16.0"],
        ["Sample Novel Biomarker", "4.2", "unit/mL", ""],
    ]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            tbl.cell(r_i, c_i).text = val

    parsed = _parse_doc(doc)
    assert parsed.metadata.fields["report_id"] == "RPT-2026-8841"
    assert parsed.metadata.fields["patient_name"] == "Test Subject"
    assert parsed.metadata.fields["collection_date"] == "2026-12-01"
    param_names = [p.parameter for p in parsed.parameters]
    assert "Report ID" not in param_names
    assert param_names == ["Hemoglobin", "Sample Novel Biomarker"]
    assert parsed.parameters[1].reference_range is None
    assert parsed.parameters[1].extraction_status == "partial"


def test_parses_multiline_and_qualitative_paragraphs():
    doc = Document()
    doc.add_paragraph("Glucose\nResult: 92 mg/dL\nReference Interval: 70-99 mg/dL")
    doc.add_paragraph("Sample Antigen Screen: Non-reactive (Reference: Non-reactive)")

    parsed = _parse_doc(doc)
    assert len(parsed.parameters) == 2
    assert parsed.parameters[0].parameter == "Glucose"
    assert parsed.parameters[0].value == "92"
    assert parsed.parameters[0].unit == "mg/dL"
    assert parsed.parameters[0].reference_range == "70-99 mg/dL"
    assert parsed.parameters[1].value == "Non-reactive"
    assert parsed.parameters[1].unit is None
    assert parsed.parameters[1].extraction_status == "complete"


def test_equal_numeric_result_and_reference_range_is_not_ambiguous():
    doc = Document()
    table = doc.add_table(rows=2, cols=4)
    for row_index, row in enumerate(
        [
            ["Parameter", "Result", "Unit", "Reference Range"],
            ["Red blood cells", "0–2", "/HPF", "0–2"],
        ]
    ):
        for column_index, value in enumerate(row):
            table.cell(row_index, column_index).text = value

    parsed = _parse_doc(doc)

    assert len(parsed.parameters) == 1
    result = parsed.parameters[0]
    assert (result.value, result.unit, result.reference_range) == ("0–2", "/HPF", "0–2")
    assert result.extraction_status == "complete"
    assert not any("matches reference range text identically" in w for w in result.validation_warnings)


def test_equivalent_numeric_range_duplicates_with_different_dashes_reconcile():
    candidates = [
        CandidateRecord(
            parameter="Red blood cells",
            normalized_parameter="red blood cells",
            value="0-2",
            unit="/HPF",
            reference_range="0-2",
            source_type="table",
            source_location=SourceLocation(
                source_type="table", location_label="Table 1, row 2"
            ),
            raw_text="Red blood cells | 0-2 | /HPF | 0-2",
        ),
        CandidateRecord(
            parameter="Red blood cells",
            normalized_parameter="red blood cells",
            value="0–2",
            unit="/HPF",
            reference_range="0–2",
            source_type="paragraph",
            source_location=SourceLocation(
                source_type="paragraph", location_label="Paragraph 3"
            ),
            raw_text="Red blood cells: 0–2 /HPF (Ref: 0–2)",
        ),
    ]

    reconciled = reconcile_records(candidates)

    assert len(reconciled.candidates) == 1
    assert reconciled.candidates[0].extraction_status == "complete"
    assert not any("conflicting" in warning.lower() for warning in reconciled.warnings)
