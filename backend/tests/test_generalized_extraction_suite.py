"""Comprehensive 22-fixture generalized extraction & field-level precision/recall suite."""

from dataclasses import dataclass
import io
import zipfile
from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from tests.conftest import make_authenticated_client

client = make_authenticated_client("gen22")
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@dataclass
class ExpectedParam:
    parameter: str
    value: str | None
    unit: str | None
    reference_range: str | None
    result_flag: str | None = None
    status: str | None = None


def _doc_to_bytes(doc: Document) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _set_vmerge(cell, val: str | None) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    vmerge = OxmlElement("w:vMerge")
    if val is not None:
        vmerge.set(qn("w:val"), val)
    tc_pr.append(vmerge)


def _build_generalized_benchmark_cases() -> list[tuple[str, bytes, list[ExpectedParam]]]:
    cases: list[tuple[str, bytes, list[ExpectedParam]]] = []

    # 1. Stacked 2-row merged table header ("Patient Result" spanning Observed + Unit)
    d1 = Document()
    t1 = d1.add_table(rows=4, cols=4)
    t1.cell(0, 0).text = "Test Name"
    t1.cell(0, 1).merge(t1.cell(0, 2)).text = "Patient Result"
    t1.cell(0, 3).text = "Reference Range"
    t1.cell(1, 0).text = ""
    t1.cell(1, 1).text = "Observed"
    t1.cell(1, 2).text = "Unit"
    t1.cell(1, 3).text = ""
    t1.cell(2, 0).text = "Hemoglobin"
    t1.cell(2, 1).text = "14.2"
    t1.cell(2, 2).text = "g/dL"
    t1.cell(2, 3).text = "13.0 - 17.0"
    t1.cell(3, 0).text = "Hematocrit"
    t1.cell(3, 1).text = "42.1"
    t1.cell(3, 2).text = "%"
    t1.cell(3, 3).text = "38.0 - 50.0"
    cases.append(
        (
            "01_stacked_2row_header",
            _doc_to_bytes(d1),
            [
                ExpectedParam("Hemoglobin", "14.2", "g/dL", "13.0 - 17.0", None, "complete"),
                ExpectedParam("Hematocrit", "42.1", "%", "38.0 - 50.0", None, "complete"),
            ],
        )
    )

    # 2. Vertically merged category column alongside Test/Result/Unit/Range
    d2 = Document()
    t2 = d2.add_table(rows=3, cols=5)
    headers = ["Category", "Parameter", "Result", "Unit", "Normal Range"]
    for i, h in enumerate(headers):
        t2.cell(0, i).text = h
    t2.cell(1, 0).text = "CBC"
    _set_vmerge(t2.cell(1, 0), "restart")
    t2.cell(1, 1).text = "RBC Count"
    t2.cell(1, 2).text = "4.9"
    t2.cell(1, 3).text = "10^6/uL"
    t2.cell(1, 4).text = "4.5 - 5.9"
    _set_vmerge(t2.cell(2, 0), None)
    t2.cell(2, 1).text = "WBC Count"
    t2.cell(2, 2).text = "7,400"
    t2.cell(2, 3).text = "/uL"
    t2.cell(2, 4).text = "4,000 - 11,000"
    cases.append(
        (
            "02_vertical_merged_category",
            _doc_to_bytes(d2),
            [
                ExpectedParam("RBC Count", "4.9", "10^6/uL", "4.5 - 5.9", None, "complete"),
                ExpectedParam("WBC Count", "7,400", "/uL", "4,000 - 11,000", None, "complete"),
            ],
        )
    )

    # 3. Explicit Flag column + Method column (Method must NOT become result_flag)
    d3 = Document()
    t3 = d3.add_table(rows=3, cols=6)
    for i, h in enumerate(["Investigation", "Observed Value", "Units", "Ref. Interval", "Flag", "Method"]):
        t3.cell(0, i).text = h
    r1 = ["Fasting Glucose", "118", "mg/dL", "70 - 99", "High", "Hexokinase"]
    r2 = ["TSH", "2.1", "uIU/mL", "0.4 - 4.2", "Normal", "Chemiluminescence"]
    for i, v in enumerate(r1):
        t3.cell(1, i).text = v
    for i, v in enumerate(r2):
        t3.cell(2, i).text = v
    cases.append(
        (
            "03_flag_vs_method_columns",
            _doc_to_bytes(d3),
            [
                ExpectedParam("Fasting Glucose", "118", "mg/dL", "70 - 99", "High", "complete"),
                ExpectedParam("TSH", "2.1", "uIU/mL", "0.4 - 4.2", "Normal", "complete"),
            ],
        )
    )

    # 4. Inline bracketed flag + unit inside value cell of 2-column table
    d4 = Document()
    t4 = d4.add_table(rows=2, cols=2)
    t4.cell(0, 0).text = "Test"
    t4.cell(0, 1).text = "Finding"
    t4.cell(1, 0).text = "Serum Potassium"
    t4.cell(1, 1).text = "Value: 5.8\nUnit: mEq/L\nReference Range: 3.5 - 5.1\nFlag: High"
    cases.append(
        (
            "04_multiline_kv_table_cell",
            _doc_to_bytes(d4),
            [
                ExpectedParam("Serum Potassium", "5.8", "mEq/L", "3.5 - 5.1", "High", "complete"),
            ],
        )
    )

    # 5. Wrapped parameter name across two lines in paragraph + KV result
    d5 = Document()
    d5.add_paragraph("Mean Corpuscular\nHemoglobin (MCH): 29.5 pg (27.0 - 32.0)")
    cases.append(
        (
            "05_wrapped_param_name",
            _doc_to_bytes(d5),
            [
                ExpectedParam("Mean Corpuscular Hemoglobin (MCH)", "29.5", "pg", "27.0 - 32.0", None, "complete"),
            ],
        )
    )

    # 6. Separate-line Result, Unit, Reference Range, and Flag in paragraphs
    d6 = Document()
    d6.add_paragraph("Serum Ferritin: 18\nUnit: ng/mL\nReference Range: 30 - 300\nFlag: Low")
    cases.append(
        (
            "06_separate_line_unit_range_flag",
            _doc_to_bytes(d6),
            [
                ExpectedParam("Serum Ferritin", "18", "ng/mL", "30 - 300", "Low", "complete"),
            ],
        )
    )

    # 7. Multi-sentence single paragraph with scientific unit
    d7 = Document()
    d7.add_paragraph(
        "Hemoglobin was measured at 13.2 g/dL (Reference range: 12.0 - 16.0). "
        "Platelet count was reported as 250 10^3/uL with a normal reference range of 150 - 400."
    )
    cases.append(
        (
            "07_multi_sentence_paragraph",
            _doc_to_bytes(d7),
            [
                ExpectedParam("Hemoglobin", "13.2", "g/dL", "12.0 - 16.0", None, "complete"),
                ExpectedParam("Platelet count", "250", "10^3/uL", "150 - 400", None, "complete"),
            ],
        )
    )

    # 8. Scientific platelet & RBC multiplier units in table
    d8 = Document()
    t8 = d8.add_table(rows=3, cols=4)
    for i, h in enumerate(["Analyte", "Value", "Unit", "Ref Range"]):
        t8.cell(0, i).text = h
    for i, v in enumerate(["Platelets", "245", "10^3/µL", "150 - 450"]):
        t8.cell(1, i).text = v
    for i, v in enumerate(["Red Blood Cells", "4.75", "x10^6/uL", "4.2 - 5.9"]):
        t8.cell(2, i).text = v
    cases.append(
        (
            "08_scientific_units",
            _doc_to_bytes(d8),
            [
                ExpectedParam("Platelets", "245", "10^3/µL", "150 - 450", None, "complete"),
                ExpectedParam("Red Blood Cells", "4.75", "x10^6/uL", "4.2 - 5.9", None, "complete"),
            ],
        )
    )

    # 9. Unfamiliar synthetic biomarker must NOT be filtered out
    d9 = Document()
    t9 = d9.add_table(rows=2, cols=4)
    for i, h in enumerate(["Analyte Name", "Result", "UOM", "Biological Reference Interval"]):
        t9.cell(0, i).text = h
    for i, v in enumerate(["Synthetic Biomarker Z-94", "18.4", "pmol/L", "5.0 - 25.0"]):
        t9.cell(1, i).text = v
    cases.append(
        (
            "09_unfamiliar_biomarker",
            _doc_to_bytes(d9),
            [
                ExpectedParam("Synthetic Biomarker Z-94", "18.4", "pmol/L", "5.0 - 25.0", None, "complete"),
            ],
        )
    )

    # 10. mc:AlternateContent Choice + Fallback text box deduplication
    d10 = Document()
    p10 = d10.add_paragraph("Regular Body Test: 4.1 mg/dL (2.0 - 6.0)")
    alt = parse_xml(
        f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" {nsdecls("w")}>'
        f'  <mc:Choice Requires="wps">'
        f'    <w:txbxContent><w:p><w:r><w:t>Boxed Sodium: 139 mmol/L (135 - 145)</w:t></w:r></w:p></w:txbxContent>'
        f'  </mc:Choice>'
        f'  <mc:Fallback>'
        f'    <w:txbxContent><w:p><w:r><w:t>Boxed Sodium: 139 mmol/L (135 - 145)</w:t></w:r></w:p></w:txbxContent>'
        f'  </mc:Fallback>'
        f'</mc:AlternateContent>'
    )
    r10 = OxmlElement("w:r")
    r10.append(alt)
    p10._p.append(r10)
    cases.append(
        (
            "10_textbox_alternate_content_dedup",
            _doc_to_bytes(d10),
            [
                ExpectedParam("Regular Body Test", "4.1", "mg/dL", "2.0 - 6.0", None, "complete"),
                ExpectedParam("Boxed Sodium", "139", "mmol/L", "135 - 145", None, "complete"),
            ],
        )
    )

    # 11. Table nested inside w:txbxContent text box
    d11 = Document()
    p11 = d11.add_paragraph()
    tb_xml = parse_xml(
        f'<w:txbxContent {nsdecls("w")}>'
        f'  <w:tbl>'
        f'    <w:tr><w:tc><w:p><w:r><w:t>Parameter</w:t></w:r></w:p></w:tc>'
        f'          <w:tc><w:p><w:r><w:t>Value</w:t></w:r></w:p></w:tc>'
        f'          <w:tc><w:p><w:r><w:t>Unit</w:t></w:r></w:p></w:tc>'
        f'          <w:tc><w:p><w:r><w:t>Reference Range</w:t></w:r></w:p></w:tc></w:tr>'
        f'    <w:tr><w:tc><w:p><w:r><w:t>Calcium</w:t></w:r></w:p></w:tc>'
        f'          <w:tc><w:p><w:r><w:t>9.4</w:t></w:r></w:p></w:tc>'
        f'          <w:tc><w:p><w:r><w:t>mg/dL</w:t></w:r></w:p></w:tc>'
        f'          <w:tc><w:p><w:r><w:t>8.5 - 10.5</w:t></w:r></w:p></w:tc></w:tr>'
        f'  </w:tbl>'
        f'</w:txbxContent>'
    )
    r11 = OxmlElement("w:r")
    r11.append(tb_xml)
    p11._p.append(r11)
    cases.append(
        (
            "11_table_inside_textbox",
            _doc_to_bytes(d11),
            [
                ExpectedParam("Calcium", "9.4", "mg/dL", "8.5 - 10.5", None, "complete"),
            ],
        )
    )

    # 12. Cross-source complementary reconciliation (paragraph summary + full table row -> 1 complete record)
    d12 = Document()
    t12 = d12.add_table(rows=2, cols=4)
    for i, h in enumerate(["Test Name", "Result", "Unit", "Reference Range"]):
        t12.cell(0, i).text = h
    for i, v in enumerate(["Serum Creatinine", "1.0", "mg/dL", "0.7 - 1.3"]):
        t12.cell(1, i).text = v
    d12.add_paragraph("Serum Creatinine was measured at 1.0 mg/dL.")
    cases.append(
        (
            "12_complementary_reconciliation",
            _doc_to_bytes(d12),
            [
                ExpectedParam("Serum Creatinine", "1.0", "mg/dL", "0.7 - 1.3", None, "complete"),
            ],
        )
    )

    # 13. Cross-source value conflict preservation -> BOTH retained & ambiguous
    d13 = Document()
    t13 = d13.add_table(rows=2, cols=4)
    for i, h in enumerate(["Test", "Value", "Unit", "Range"]):
        t13.cell(0, i).text = h
    for i, v in enumerate(["Uric Acid", "6.2", "mg/dL", "3.5 - 7.2"]):
        t13.cell(1, i).text = v
    d13.add_paragraph("Uric Acid: 7.9 mg/dL (3.5 - 7.2)")
    cases.append(
        (
            "13_value_conflict_preservation",
            _doc_to_bytes(d13),
            [
                ExpectedParam("Uric Acid", "6.2", "mg/dL", "3.5 - 7.2", None, "ambiguous"),
                ExpectedParam("Uric Acid", "7.9", "mg/dL", "3.5 - 7.2", None, "ambiguous"),
            ],
        )
    )

    # 14. Cross-source unit conflict preservation -> BOTH retained & ambiguous
    d14 = Document()
    d14.add_paragraph("Triglycerides: 150 mg/dL (0 - 150)")
    d14.add_paragraph("Triglycerides: 150 mmol/L (0 - 150)")
    cases.append(
        (
            "14_unit_conflict_preservation",
            _doc_to_bytes(d14),
            [
                ExpectedParam("Triglycerides", "150", "mg/dL", "0 - 150", None, "ambiguous"),
                ExpectedParam("Triglycerides", "150", "mmol/L", "0 - 150", None, "ambiguous"),
            ],
        )
    )

    # 15. Headerless 5-column table with explicit Flag column inferred safely
    d15 = Document()
    t15 = d15.add_table(rows=2, cols=5)
    for i, v in enumerate(["ALT", "52", "U/L", "7 - 45", "High"]):
        t15.cell(0, i).text = v
    for i, v in enumerate(["AST", "28", "U/L", "8 - 40", "Normal"]):
        t15.cell(1, i).text = v
    cases.append(
        (
            "15_headerless_5col_with_flag",
            _doc_to_bytes(d15),
            [
                ExpectedParam("ALT", "52", "U/L", "7 - 45", "High", "complete"),
                ExpectedParam("AST", "28", "U/L", "8 - 40", "Normal", "complete"),
            ],
        )
    )

    # 16. Missing value + valid range -> partial (NOT complete, NOT failed)
    d16 = Document()
    t16 = d16.add_table(rows=2, cols=4)
    for i, h in enumerate(["Parameter", "Result", "Unit", "Reference Range"]):
        t16.cell(0, i).text = h
    for i, v in enumerate(["Vitamin D", "Pending", "ng/mL", "30 - 100"]):
        t16.cell(1, i).text = v
    cases.append(
        (
            "16_pending_value_partial",
            _doc_to_bytes(d16),
            [
                ExpectedParam("Vitamin D", None, "ng/mL", "30 - 100", None, "partial"),
            ],
        )
    )

    # 17. Numeric-only invalid parameter row -> ambiguous
    d17 = Document()
    t17 = d17.add_table(rows=2, cols=4)
    for i, h in enumerate(["Parameter", "Value", "Unit", "Range"]):
        t17.cell(0, i).text = h
    for i, v in enumerate(["12345", "9.0", "mg/dL", "5.0 - 10.0"]):
        t17.cell(1, i).text = v
    cases.append(
        (
            "17_non_alphabetic_param_ambiguous",
            _doc_to_bytes(d17),
            [
                ExpectedParam("12345", "9.0", "mg/dL", "5.0 - 10.0", None, "ambiguous"),
            ],
        )
    )

    # 18. Nested table inside outer container cell
    d18 = Document()
    outer = d18.add_table(rows=1, cols=1)
    inner = outer.cell(0, 0).add_table(rows=2, cols=4)
    for i, h in enumerate(["Analyte", "Observed", "Units", "Ref Interval"]):
        inner.cell(0, i).text = h
    for i, v in enumerate(["HbA1c", "5.7", "%", "4.0 - 5.6"]):
        inner.cell(1, i).text = v
    cases.append(
        (
            "18_nested_table",
            _doc_to_bytes(d18),
            [
                ExpectedParam("HbA1c", "5.7", "%", "4.0 - 5.6", None, "complete"),
            ],
        )
    )

    # 19. Repeated table header rows + header/footer metadata separation
    d19 = Document()
    d19.sections[0].header.paragraphs[0].text = "Report ID: GEN-1900 | Patient Name: Benchmark User"
    t19 = d19.add_table(rows=4, cols=4)
    for r_i, row in enumerate(
        [
            ["Test Name", "Result", "Unit", "Reference Range"],
            ["Bilirubin Total", "0.9", "mg/dL", "0.2 - 1.2"],
            ["Test Name", "Result", "Unit", "Reference Range"],
            ["Alkaline Phosphatase", "78", "U/L", "44 - 147"],
        ]
    ):
        for c_i, val in enumerate(row):
            t19.cell(r_i, c_i).text = val
    cases.append(
        (
            "19_repeated_table_headers",
            _doc_to_bytes(d19),
            [
                ExpectedParam("Bilirubin Total", "0.9", "mg/dL", "0.2 - 1.2", None, "complete"),
                ExpectedParam("Alkaline Phosphatase", "78", "U/L", "44 - 147", None, "complete"),
            ],
        )
    )

    # 20. Inline parenthesized flag inside single-line paragraph + qualitative parameter
    d20 = Document()
    d20.add_paragraph("LDL Cholesterol: 148 mg/dL (High) | Ref: <100")
    d20.add_paragraph("HIV 1 & 2 Antibody: Non-Reactive (Normal: Non-Reactive)")
    cases.append(
        (
            "20_inline_flag_and_qualitative",
            _doc_to_bytes(d20),
            [
                ExpectedParam("LDL Cholesterol", "148", "mg/dL", "<100", "High", "complete"),
                ExpectedParam("HIV 1 & 2 Antibody", "Non-Reactive", None, "Non-Reactive", None, "complete"),
            ],
        )
    )

    return cases


def test_20_extractable_generalized_cases_and_precision_recall_metrics():
    cases = _build_generalized_benchmark_cases()

    true_positives = 0
    false_positives = 0
    false_negatives = 0

    field_totals = {"parameter": 0, "value": 0, "unit": 0, "reference_range": 0, "result_flag": 0}
    field_hits = {"parameter": 0, "value": 0, "unit": 0, "reference_range": 0, "result_flag": 0}

    for case_name, payload, expected_list in cases:
        resp = client.post(
            "/api/reports/upload",
            files={"file": (f"{case_name}.docx", payload, DOCX_MIME)},
        )
        assert resp.status_code == 200, f"{case_name} failed HTTP 200"
        body = resp.json()
        actual_list = body["parameters"]

        matched_here = min(len(expected_list), len(actual_list))
        true_positives += matched_here
        if len(actual_list) > len(expected_list):
            false_positives += len(actual_list) - len(expected_list)
        if len(expected_list) > len(actual_list):
            false_negatives += len(expected_list) - len(actual_list)

        assert len(actual_list) == len(expected_list), (
            f"{case_name}: expected {len(expected_list)} records, got {len(actual_list)}: {actual_list}"
        )

        # Verify summary counts align with statuses
        assert (
            body["complete_count"]
            + body["partial_count"]
            + body["ambiguous_count"]
            + body["failed_count"]
            == body["parameter_count"]
        )

        for exp, act in zip(expected_list, actual_list):
            for fname in ("parameter", "value", "unit", "reference_range", "result_flag"):
                field_totals[fname] += 1
                if act[fname] == getattr(exp, fname):
                    field_hits[fname] += 1
            if exp.status is not None:
                assert act["extraction_status"] == exp.status, (
                    f"{case_name} ({exp.parameter}): expected status {exp.status}, got {act['extraction_status']} ({act['validation_warnings']})"
                )

    precision = true_positives / (true_positives + false_positives)
    recall = true_positives / (true_positives + false_negatives)

    assert precision == 1.0, f"Expected precision=1.0, got {precision:.3f}"
    assert recall == 1.0, f"Expected recall=1.0, got {recall:.3f}"
    for fname in field_totals:
        acc = field_hits[fname] / field_totals[fname]
        assert acc == 1.0, f"Field '{fname}' accuracy {acc:.3f} ({field_hits[fname]}/{field_totals[fname]})"


def test_case_21_embedded_image_and_ole_warnings():
    d = Document()
    d.add_paragraph("Albumin: 4.3 g/dL (3.5 - 5.0)")
    ole_xml = parse_xml(
        f'<w:object {nsdecls("w")}><o:OLEObject xmlns:o="urn:schemas-microsoft-com:office:office" Type="Embed"/></w:object>'
    )
    img_xml = parse_xml(
        f'<w:pict {nsdecls("w")}><v:shape xmlns:v="urn:schemas-microsoft-com:vml"><v:imagedata/></v:shape></w:pict>'
    )
    d.paragraphs[0]._p.append(ole_xml)
    d.paragraphs[0]._p.append(img_xml)

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("21_embedded_ole_and_image.docx", _doc_to_bytes(d), DOCX_MIME)},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["document_structure"]["has_embedded_objects"] is True
    assert body["document_structure"]["has_images"] is True
    warnings_joined = " ".join(body["unsupported_content_warnings"]).lower()
    assert "ole" in warnings_joined
    assert "image" in warnings_joined


def test_case_22_failed_invalid_or_corrupted_docx_handling():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types></Types>")
        zf.writestr("word/document.xml", "<w:document><unclosed")
    corrupted = buf.getvalue()[:-20]

    resp_bad = client.post(
        "/api/reports/upload",
        files={"file": ("22_corrupted.docx", corrupted, DOCX_MIME)},
    )
    assert resp_bad.status_code == 400

    empty_doc = Document()
    resp_empty_doc = client.post(
        "/api/reports/upload",
        files={"file": ("22_empty.docx", _doc_to_bytes(empty_doc), DOCX_MIME)},
    )
    assert resp_empty_doc.status_code == 200
    assert resp_empty_doc.json()["parameter_count"] == 0
