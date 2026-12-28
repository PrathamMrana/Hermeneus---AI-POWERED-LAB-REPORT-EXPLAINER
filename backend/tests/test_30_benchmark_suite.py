"""Independent 30-fixture benchmark & precision/recall/accuracy suite."""

from dataclasses import dataclass
import io
from pathlib import Path
import zipfile
from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from tests.conftest import make_authenticated_client

client = make_authenticated_client("bench30")
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@dataclass(frozen=True)
class GoldRecord:
    parameter: str
    value: str | None
    unit: str | None
    reference_range: str | None
    result_flag: str | None = None
    expected_status: str | None = None


def _to_bytes(doc: Document) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _set_vmerge(cell, val: str | None) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:vMerge")
    if val is not None:
        el.set(qn("w:val"), val)
    tc_pr.append(el)


def _build_28_extractable_fixtures() -> list[tuple[str, bytes, list[GoldRecord]]]:
    fixtures: list[tuple[str, bytes, list[GoldRecord]]] = []

    # 01. Standard table-only report
    d1 = Document()
    t1 = d1.add_table(rows=3, cols=4)
    for r_i, row in enumerate([
        ["Parameter", "Value", "Unit", "Reference Range"],
        ["Hemoglobin", "13.5", "g/dL", "12.0 - 16.0"],
        ["WBC Count", "7,200", "/uL", "4,000 - 11,000"],
    ]):
        for c_i, v in enumerate(row):
            t1.cell(r_i, c_i).text = v
    fixtures.append(("01_standard_table_only", _to_bytes(d1), [
        GoldRecord("Hemoglobin", "13.5", "g/dL", "12.0 - 16.0", None, "complete"),
        GoldRecord("WBC Count", "7,200", "/uL", "4,000 - 11,000", None, "complete"),
    ]))

    # 02. Paragraph-only report
    d2 = Document()
    d2.add_paragraph("Fasting Glucose: 94 mg/dL (70 - 99)")
    d2.add_paragraph("Serum Creatinine: 0.9 mg/dL (Ref: 0.7 - 1.3)")
    fixtures.append(("02_paragraph_only", _to_bytes(d2), [
        GoldRecord("Fasting Glucose", "94", "mg/dL", "70 - 99", None, "complete"),
        GoldRecord("Serum Creatinine", "0.9", "mg/dL", "0.7 - 1.3", None, "complete"),
    ]))

    # 03. Mixed-content report (tables + paragraphs)
    d3 = Document()
    t3 = d3.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["Test Name", "Result", "Unit", "Normal Range"],
        ["Sodium", "140", "mmol/L", "135 - 145"],
    ]):
        for c_i, v in enumerate(row):
            t3.cell(r_i, c_i).text = v
    d3.add_paragraph("Potassium: 4.3 mEq/L (3.5 - 5.1)")
    fixtures.append(("03_mixed_content", _to_bytes(d3), [
        GoldRecord("Sodium", "140", "mmol/L", "135 - 145", None, "complete"),
        GoldRecord("Potassium", "4.3", "mEq/L", "3.5 - 5.1", None, "complete"),
    ]))

    # 04. Multiple tables in one report
    d4 = Document()
    ta = d4.add_table(rows=2, cols=4)
    for r_i, row in enumerate([["Test", "Value", "Unit", "Range"], ["ALT", "32", "U/L", "7 - 45"]]):
        for c_i, v in enumerate(row):
            ta.cell(r_i, c_i).text = v
    tb = d4.add_table(rows=2, cols=4)
    for r_i, row in enumerate([["Test", "Value", "Unit", "Range"], ["AST", "29", "U/L", "8 - 40"]]):
        for c_i, v in enumerate(row):
            tb.cell(r_i, c_i).text = v
    fixtures.append(("04_multiple_tables", _to_bytes(d4), [
        GoldRecord("ALT", "32", "U/L", "7 - 45", None, "complete"),
        GoldRecord("AST", "29", "U/L", "8 - 40", None, "complete"),
    ]))

    # 05. Different column orders (both headered & headerless reversed order)
    d5 = Document()
    t5a = d5.add_table(rows=2, cols=5)
    for r_i, row in enumerate([
        ["Reference Range", "Observed", "Flag", "Unit", "Parameter"],
        ["0.4 - 4.2", "5.9", "High", "uIU/mL", "TSH"],
    ]):
        for c_i, v in enumerate(row):
            t5a.cell(r_i, c_i).text = v
    t5b = d5.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["3.5 - 5.0", "4.2", "g/dL", "Serum Albumin"],
        ["0.2 - 1.2", "0.8", "mg/dL", "Total Bilirubin"],
    ]):
        for c_i, v in enumerate(row):
            t5b.cell(r_i, c_i).text = v
    fixtures.append(("05_different_column_orders", _to_bytes(d5), [
        GoldRecord("TSH", "5.9", "uIU/mL", "0.4 - 4.2", "High", "complete"),
        GoldRecord("Serum Albumin", "4.2", "g/dL", "3.5 - 5.0", None, "complete"),
        GoldRecord("Total Bilirubin", "0.8", "mg/dL", "0.2 - 1.2", None, "complete"),
    ]))

    # 06. Different header names
    d6 = Document()
    t6 = d6.add_table(rows=2, cols=5)
    for r_i, row in enumerate([
        ["Analyte Name", "Measured Value", "UOM", "Bio. Ref. Interval", "Abnormal Flag"],
        ["Ferritin", "14", "ng/mL", "30 - 300", "Low"],
    ]):
        for c_i, v in enumerate(row):
            t6.cell(r_i, c_i).text = v
    fixtures.append(("06_different_header_names", _to_bytes(d6), [
        GoldRecord("Ferritin", "14", "ng/mL", "30 - 300", "Low", "complete"),
    ]))

    # 07. Missing header rows
    d7 = Document()
    t7 = d7.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["Calcium", "9.6", "mg/dL", "8.5 - 10.5"],
        ["Magnesium", "2.1", "mg/dL", "1.7 - 2.3"],
    ]):
        for c_i, v in enumerate(row):
            t7.cell(r_i, c_i).text = v
    fixtures.append(("07_missing_header_rows", _to_bytes(d7), [
        GoldRecord("Calcium", "9.6", "mg/dL", "8.5 - 10.5", None, "complete"),
        GoldRecord("Magnesium", "2.1", "mg/dL", "1.7 - 2.3", None, "complete"),
    ]))

    # 08. Multi-row stacked headers
    d8 = Document()
    t8 = d8.add_table(rows=3, cols=4)
    t8.cell(0, 0).text = "Investigation"
    t8.cell(0, 1).merge(t8.cell(0, 2)).text = "Patient Result"
    t8.cell(0, 3).text = "Reference Range"
    t8.cell(1, 0).text = ""
    t8.cell(1, 1).text = "Result"
    t8.cell(1, 2).text = "Unit"
    t8.cell(1, 3).text = ""
    for c_i, v in enumerate(["Hematocrit", "43.5", "%", "38.0 - 50.0"]):
        t8.cell(2, c_i).text = v
    fixtures.append(("08_multirow_headers", _to_bytes(d8), [
        GoldRecord("Hematocrit", "43.5", "%", "38.0 - 50.0", None, "complete"),
    ]))

    # 09. Merged cells (horizontal section banner + vertical category merge)
    d9 = Document()
    t9 = d9.add_table(rows=4, cols=5)
    for c_i, v in enumerate(["Panel", "Parameter", "Result", "Unit", "Reference Range"]):
        t9.cell(0, c_i).text = v
    t9.cell(1, 0).merge(t9.cell(1, 4)).text = "LIPID PROFILE"
    t9.cell(2, 0).text = "Lipids"
    _set_vmerge(t9.cell(2, 0), "restart")
    for c_i, v in enumerate(["Total Cholesterol", "192", "mg/dL", "<200"]):
        t9.cell(2, c_i + 1).text = v
    _set_vmerge(t9.cell(3, 0), None)
    for c_i, v in enumerate(["HDL Cholesterol", "56", "mg/dL", ">40"]):
        t9.cell(3, c_i + 1).text = v
    fixtures.append(("09_merged_cells", _to_bytes(d9), [
        GoldRecord("Total Cholesterol", "192", "mg/dL", "<200", None, "complete"),
        GoldRecord("HDL Cholesterol", "56", "mg/dL", ">40", None, "complete"),
    ]))

    # 10. Empty result cells
    d10 = Document()
    t10 = d10.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["Parameter", "Observed Value", "Unit", "Reference Range"],
        ["Vitamin B12", "", "pg/mL", "200 - 900"],
    ]):
        for c_i, v in enumerate(row):
            t10.cell(r_i, c_i).text = v
    fixtures.append(("10_empty_result_cells", _to_bytes(d10), [
        GoldRecord("Vitamin B12", None, "pg/mL", "200 - 900", None, "partial"),
    ]))

    # 11. Empty reference range cells
    d11 = Document()
    t11 = d11.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["Parameter", "Result", "Unit", "Reference Range"],
        ["D-Dimer", "210", "ng/mL", ""],
    ]):
        for c_i, v in enumerate(row):
            t11.cell(r_i, c_i).text = v
    fixtures.append(("11_empty_reference_range_cells", _to_bytes(d11), [
        GoldRecord("D-Dimer", "210", "ng/mL", None, None, "partial"),
    ]))

    # 12. Multi-line parameter names (paragraph wrap + 2-row table wrap)
    d12 = Document()
    d12.add_paragraph("Mean Corpuscular\nHemoglobin (MCH): 29.8 pg (27.0 - 32.0)")
    t12 = d12.add_table(rows=3, cols=4)
    for c_i, v in enumerate(["Parameter", "Result", "Unit", "Range"]):
        t12.cell(0, c_i).text = v
    for c_i, v in enumerate(["Mean Corpuscular Hemoglobin", "33.5", "g/dL", "32.0 - 36.0"]):
        t12.cell(1, c_i).text = v
    t12.cell(2, 0).text = "Concentration (MCHC)"
    fixtures.append(("12_multiline_parameter_names", _to_bytes(d12), [
        GoldRecord("Mean Corpuscular Hemoglobin Concentration (MCHC)", "33.5", "g/dL", "32.0 - 36.0", None, "complete"),
        GoldRecord("Mean Corpuscular Hemoglobin (MCH)", "29.8", "pg", "27.0 - 32.0", None, "complete"),
    ]))

    # 13. Separate-line units
    d13 = Document()
    d13.add_paragraph("Hemoglobin: 13.5\nUnit: g/dL\nReference Range: 12.0 - 16.0")
    d13.add_paragraph("BUN: 15\nmg/dL\n(7 - 20)")
    fixtures.append(("13_separate_line_units", _to_bytes(d13), [
        GoldRecord("Hemoglobin", "13.5", "g/dL", "12.0 - 16.0", None, "complete"),
        GoldRecord("BUN", "15", "mg/dL", "7 - 20", None, "complete"),
    ]))

    # 14. Separate-line & separate-sentence reference ranges
    d14 = Document()
    d14.add_paragraph("Glucose was measured at 92 mg/dL. Laboratory reference interval: 70–99 mg/dL.")
    fixtures.append(("14_separate_sentence_ref_range", _to_bytes(d14), [
        GoldRecord("Glucose", "92", "mg/dL", "70–99 mg/dL", None, "complete"),
    ]))

    # 15. Multiple parameters in single paragraphs (semicolon + multi-sentence)
    d15 = Document()
    d15.add_paragraph("Chloride: 102 mEq/L (98 - 107); Bicarbonate: 24 mEq/L (22 - 29)")
    d15.add_paragraph(
        "Urea was measured at 28 mg/dL (Reference range: 15 - 40). "
        "Phosphorus was reported as 3.6 mg/dL (Reference range: 2.5 - 4.5)."
    )
    fixtures.append(("15_multiple_params_in_paragraphs", _to_bytes(d15), [
        GoldRecord("Chloride", "102", "mEq/L", "98 - 107", None, "complete"),
        GoldRecord("Bicarbonate", "24", "mEq/L", "22 - 29", None, "complete"),
        GoldRecord("Urea", "28", "mg/dL", "15 - 40", None, "complete"),
        GoldRecord("Phosphorus", "3.6", "mg/dL", "2.5 - 4.5", None, "complete"),
    ]))

    # 16. Qualitative results
    d16 = Document()
    d16.add_paragraph("HBsAg Screen: Non-Reactive (Normal: Non-Reactive)")
    d16.add_paragraph("Urine Glucose: Trace (Normal: Nil)")
    fixtures.append(("16_qualitative_results", _to_bytes(d16), [
        GoldRecord("HBsAg Screen", "Non-Reactive", None, "Non-Reactive", None, "complete"),
        GoldRecord("Urine Glucose", "Trace", None, "Nil", None, "complete"),
    ]))

    # 17. Numeric inequalities
    d17 = Document()
    t17 = d17.add_table(rows=3, cols=4)
    for r_i, row in enumerate([
        ["Test", "Result", "Unit", "Reference Range"],
        ["CRP", "<5", "mg/L", "<10"],
        ["Anti-HBs", ">200", "mIU/mL", ">=10"],
    ]):
        for c_i, v in enumerate(row):
            t17.cell(r_i, c_i).text = v
    fixtures.append(("17_numeric_inequalities", _to_bytes(d17), [
        GoldRecord("CRP", "<5", "mg/L", "<10", None, "complete"),
        GoldRecord("Anti-HBs", ">200", "mIU/mL", ">=10", None, "complete"),
    ]))

    # 18. Scientific notation
    d18 = Document()
    t18 = d18.add_table(rows=3, cols=4)
    for r_i, row in enumerate([
        ["Test", "Value", "Unit", "Reference Range"],
        ["Viral Load", "1.25e6", "copies/mL", "<20"],
        ["RBC Count", "4.75", "x10^6/uL", "4.2 - 5.9"],
    ]):
        for c_i, v in enumerate(row):
            t18.cell(r_i, c_i).text = v
    fixtures.append(("18_scientific_notation", _to_bytes(d18), [
        GoldRecord("Viral Load", "1.25e6", "copies/mL", "<20", None, "complete"),
        GoldRecord("RBC Count", "4.75", "x10^6/uL", "4.2 - 5.9", None, "complete"),
    ]))

    # 19. Duplicate parameters (consolidated across table + sentence)
    d19 = Document()
    t19 = d19.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["Test", "Value", "Unit", "Range"],
        ["Creatinine", "1.1", "mg/dL", "0.7 - 1.3"],
    ]):
        for c_i, v in enumerate(row):
            t19.cell(r_i, c_i).text = v
    d19.add_paragraph("Creatinine was measured at 1.1 mg/dL (Reference range: 0.7 - 1.3).")
    fixtures.append(("19_duplicate_parameters", _to_bytes(d19), [
        GoldRecord("Creatinine", "1.1", "mg/dL", "0.7 - 1.3", None, "complete"),
    ]))

    # 20. Conflicting records -> both retained & flagged ambiguous
    d20 = Document()
    t20 = d20.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["Test", "Value", "Unit", "Range"],
        ["LDL Cholesterol", "110", "mg/dL", "<100"],
    ]):
        for c_i, v in enumerate(row):
            t20.cell(r_i, c_i).text = v
    d20.add_paragraph("LDL Cholesterol: 138 mg/dL (<100)")
    fixtures.append(("20_conflicting_records", _to_bytes(d20), [
        GoldRecord("LDL Cholesterol", "110", "mg/dL", "<100", None, "ambiguous"),
        GoldRecord("LDL Cholesterol", "138", "mg/dL", "<100", None, "ambiguous"),
    ]))

    # 21. Metadata + administrative signatures/disclaimers + <w:sdt> content control
    d21 = Document()
    d21.add_paragraph("Registration No: REG-7712 | Specimen Source: Whole Blood")
    d21.add_paragraph("Reviewed by: Dr. Admin")
    d21.add_paragraph("Disclaimer: For clinical correlation only.")
    sdt = parse_xml(
        f'<w:sdt {nsdecls("w")}><w:sdtContent><w:p><w:r><w:t>HbA1c: 5.5 % (4.0 - 5.6)</w:t></w:r></w:p></w:sdtContent></w:sdt>'
    )
    d21.element.body.append(sdt)
    fixtures.append(("21_metadata_and_sdt_filtering", _to_bytes(d21), [
        GoldRecord("HbA1c", "5.5", "%", "4.0 - 5.6", None, "complete"),
    ]))

    # 22. Multi-section documents
    d22 = Document()
    d22.add_paragraph("Hemoglobin: 13.8 g/dL (12.0 - 16.0)")
    d22.add_section()
    d22.add_paragraph("TSH: 1.9 uIU/mL (0.4 - 4.2)")
    fixtures.append(("22_multi_section", _to_bytes(d22), [
        GoldRecord("Hemoglobin", "13.8", "g/dL", "12.0 - 16.0", None, "complete"),
        GoldRecord("TSH", "1.9", "uIU/mL", "0.4 - 4.2", None, "complete"),
    ]))

    # 23. Multi-page documents
    d23 = Document()
    d23.add_paragraph("Sodium: 138 mmol/L (135 - 145)")
    d23.add_page_break()
    d23.add_paragraph("Potassium: 4.1 mmol/L (3.5 - 5.1)")
    fixtures.append(("23_multi_page", _to_bytes(d23), [
        GoldRecord("Sodium", "138", "mmol/L", "135 - 145", None, "complete"),
        GoldRecord("Potassium", "4.1", "mmol/L", "3.5 - 5.1", None, "complete"),
    ]))

    # 24. Repeated headers across pages/tables
    d24 = Document()
    d24.sections[0].header.paragraphs[0].text = "Report ID: RPT-R24 | Patient Name: Benchmark 24"
    t24 = d24.add_table(rows=4, cols=4)
    for r_i, row in enumerate([
        ["Test", "Result", "Unit", "Reference Range"],
        ["Alkaline Phosphatase", "82", "U/L", "44 - 147"],
        ["Test", "Result", "Unit", "Reference Range"],
        ["GGT", "24", "U/L", "9 - 48"],
    ]):
        for c_i, v in enumerate(row):
            t24.cell(r_i, c_i).text = v
    fixtures.append(("24_repeated_headers", _to_bytes(d24), [
        GoldRecord("Alkaline Phosphatase", "82", "U/L", "44 - 147", None, "complete"),
        GoldRecord("GGT", "24", "U/L", "9 - 48", None, "complete"),
    ]))

    # 25. Irregular spacing, tabs, zero-width chars, and ALL-CAPS parameter names
    d25 = Document()
    d25.add_paragraph("HEMOGLOBIN:\t14.1\u00a0g/dL\u200b   (12.0 - 16.0)")
    d25.add_paragraph("TSH:  2.4   uIU/mL  (0.4 - 4.2)")
    fixtures.append(("25_irregular_spacing_allcaps", _to_bytes(d25), [
        GoldRecord("HEMOGLOBIN", "14.1", "g/dL", "12.0 - 16.0", None, "complete"),
        GoldRecord("TSH", "2.4", "uIU/mL", "0.4 - 4.2", None, "complete"),
    ]))

    # 26. Floating text boxes
    d26 = Document()
    p26 = d26.add_paragraph("Body Calcium: 9.2 mg/dL (8.5 - 10.5)")
    txbx = parse_xml(
        f'<w:txbxContent {nsdecls("w")}><w:p><w:r><w:t>Boxed Zinc: 88 ug/dL (60 - 120)</w:t></w:r></w:p></w:txbxContent>'
    )
    r26 = OxmlElement("w:r")
    r26.append(txbx)
    p26._p.append(r26)
    fixtures.append(("26_floating_text_boxes", _to_bytes(d26), [
        GoldRecord("Body Calcium", "9.2", "mg/dL", "8.5 - 10.5", None, "complete"),
        GoldRecord("Boxed Zinc", "88", "ug/dL", "60 - 120", None, "complete"),
    ]))

    # 27. Embedded images (retained parameters + explicit image warning)
    d27 = Document()
    p27 = d27.add_paragraph("Serum Iron: 95 ug/dL (60 - 170)")
    p27._p.append(parse_xml(f'<w:pict {nsdecls("w")}><v:shape xmlns:v="urn:schemas-microsoft-com:vml"><v:imagedata/></v:shape></w:pict>'))
    fixtures.append(("27_embedded_images", _to_bytes(d27), [
        GoldRecord("Serum Iron", "95", "ug/dL", "60 - 170", None, "complete"),
    ]))

    # 28. Unknown parameter names never discarded
    d28 = Document()
    t28 = d28.add_table(rows=2, cols=4)
    for r_i, row in enumerate([
        ["Analyte", "Observed", "Unit", "Reference Range"],
        ["Synthetic Novel Biomarker X-77", "14.6 High", "pmol/L", "2.0 - 10.0"],
    ]):
        for c_i, v in enumerate(row):
            t28.cell(r_i, c_i).text = v
    fixtures.append(("28_unknown_parameters", _to_bytes(d28), [
        GoldRecord("Synthetic Novel Biomarker X-77", "14.6", "pmol/L", "2.0 - 10.0", "High", "complete"),
    ]))

    return fixtures


def test_benchmark_28_extractable_fixtures_metrics():
    fixtures = _build_28_extractable_fixtures()
    assert len(fixtures) == 28

    tp_param = fp_param = fn_param = 0
    tp_val = fp_val = fn_val = 0
    tp_unit = fp_unit = fn_unit = 0
    tp_range = fp_range = fn_range = 0
    flag_hits = flag_total = 0
    exact_record_hits = exact_record_total = 0

    for name, payload, gold_list in fixtures:
        resp = client.post(
            "/api/reports/upload",
            files={"file": (f"{name}.docx", payload, DOCX_MIME)},
        )
        assert resp.status_code == 200, f"{name} returned {resp.status_code}"
        body = resp.json()
        actual_list = body["parameters"]

        # Structural fixture-specific checks
        if name == "10_empty_result_cells":
            assert actual_list[0]["value"] is None
            assert actual_list[0]["extraction_status"] == "partial"
        if name == "19_duplicate_parameters":
            assert any("reconciled" in w.lower() or "duplicate" in w.lower() for w in body["warnings"])
        if name == "21_metadata_and_sdt_filtering":
            assert body["metadata"]["fields"]["patient_id"] == "REG-7712"
            assert body["metadata"]["fields"]["specimen"] == "Whole Blood"
        if name == "22_multi_section":
            assert body["document_structure"]["section_count"] == 2
        if name == "27_embedded_images":
            assert body["document_structure"]["has_images"] is True
            assert any("image" in w.lower() for w in body["unsupported_content_warnings"])

        assert len(actual_list) == len(gold_list), (
            f"{name}: expected {len(gold_list)} records, got {len(actual_list)}: {actual_list}"
        )

        for gold, act in zip(gold_list, actual_list):
            exact_record_total += 1
            flag_total += 1

            if act["parameter"] == gold.parameter:
                tp_param += 1
            else:
                fp_param += 1
                fn_param += 1

            if act["value"] == gold.value:
                tp_val += 1
            else:
                if act["value"] is not None:
                    fp_val += 1
                if gold.value is not None:
                    fn_val += 1

            if act["unit"] == gold.unit:
                tp_unit += 1
            else:
                if act["unit"] is not None:
                    fp_unit += 1
                if gold.unit is not None:
                    fn_unit += 1

            if act["reference_range"] == gold.reference_range:
                tp_range += 1
            else:
                if act["reference_range"] is not None:
                    fp_range += 1
                if gold.reference_range is not None:
                    fn_range += 1

            if act["result_flag"] == gold.result_flag:
                flag_hits += 1

            if (
                act["parameter"] == gold.parameter
                and act["value"] == gold.value
                and act["unit"] == gold.unit
                and act["reference_range"] == gold.reference_range
                and act["result_flag"] == gold.result_flag
                and (gold.expected_status is None or act["extraction_status"] == gold.expected_status)
            ):
                exact_record_hits += 1

    param_precision = tp_param / (tp_param + fp_param)
    param_recall = tp_param / (tp_param + fn_param)
    val_precision = tp_val / (tp_val + fp_val)
    val_recall = tp_val / (tp_val + fn_val)
    unit_precision = tp_unit / (tp_unit + fp_unit)
    unit_recall = tp_unit / (tp_unit + fn_unit)
    range_precision = tp_range / (tp_range + fp_range)
    range_recall = tp_range / (tp_range + fn_range)
    flag_accuracy = flag_hits / flag_total
    exact_match_rate = exact_record_hits / exact_record_total

    assert param_precision == 1.0
    assert param_recall == 1.0
    assert val_precision == 1.0
    assert val_recall == 1.0
    assert unit_precision == 1.0
    assert unit_recall == 1.0
    assert range_precision == 1.0
    assert range_recall == 1.0
    assert flag_accuracy == 1.0
    assert exact_match_rate == 1.0


def test_fixture_29_empty_docx():
    resp_zero = client.post(
        "/api/reports/upload",
        files={"file": ("29_zero.docx", b"", DOCX_MIME)},
    )
    assert resp_zero.status_code == 400

    blank = Document()
    resp_blank = client.post(
        "/api/reports/upload",
        files={"file": ("29_blank.docx", _to_bytes(blank), DOCX_MIME)},
    )
    assert resp_blank.status_code == 200
    assert resp_blank.json()["parameter_count"] == 0


def test_fixture_30_corrupted_docx():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types></Types>")
        zf.writestr("word/document.xml", "<w:document><broken")
    resp = client.post(
        "/api/reports/upload",
        files={"file": ("30_corrupted.docx", buf.getvalue()[:-18], DOCX_MIME)},
    )
    assert resp.status_code == 400


def test_diverse_panel_and_edge_structure_fixtures():
    """Verify general fixes across delayed headers, pseudo-tables, digit/hyphen names, stratified ranges, and distinct panel contexts."""
    # A. Delayed header row (row 3) + inline metadata row + 2-col compact range + stratified reference range > 48 chars
    d_a = Document()
    t_a = d_a.add_table(rows=7, cols=4)
    t_a.cell(0, 0).merge(t_a.cell(0, 3)).text = "DEPARTMENT OF CLINICAL BIOCHEMISTRY"
    t_a.cell(1, 0).merge(t_a.cell(1, 1)).text = "Specimen: Fasting Serum"
    t_a.cell(1, 2).merge(t_a.cell(1, 3)).text = "Collected: 2026-12-08"
    t_a.cell(2, 0).merge(t_a.cell(2, 3)).text = "LIPID & LIVER PANEL"
    for c_i, h in enumerate(["Investigation", "Observed", "Unit", "Reference Interval"]):
        t_a.cell(3, c_i).text = h
    for c_i, v in enumerate(["Total Bilirubin", "0.9", "mg/dL", "0.2 - 1.2"]):
        t_a.cell(4, c_i).text = v
    t_a.cell(5, 0).merge(t_a.cell(5, 1)).text = "Sample ID: SMP-409"
    t_a.cell(5, 2).merge(t_a.cell(5, 3)).text = "Method: Enzymatic"
    for c_i, v in enumerate(["Total Cholesterol", "185", "mg/dL", "Desirable: <200 | Borderline: 200-239 | High: >=240"]):
        t_a.cell(6, c_i).text = v

    r_a = client.post(
        "/api/reports/upload",
        files={"file": ("diverse_delayed_header.docx", _to_bytes(d_a), DOCX_MIME)},
    ).json()
    assert r_a["parameter_count"] == 2
    assert r_a["complete_count"] == 2
    assert r_a["metadata"]["fields"]["specimen"] == "Fasting Serum"
    assert r_a["metadata"]["fields"]["collection_date"] == "2026-12-08"
    assert r_a["metadata"]["fields"]["sample_id"] == "SMP-409"

    # B. Tab-delimited pseudo-table paragraphs without Word <w:tbl>
    d_b = Document()
    d_b.add_paragraph("Thyroid Profile\nAnalyte\tObserved Value\tUnit\tReference Range\nTSH\t2.1\tuIU/mL\t0.4 - 4.2\nFree T4\t1.3\tng/dL\t0.8 - 1.8")
    r_b = client.post(
        "/api/reports/upload",
        files={"file": ("diverse_pseudo_table.docx", _to_bytes(d_b), DOCX_MIME)},
    ).json()
    assert r_b["parameter_count"] == 2
    assert [p["parameter"] for p in r_b["parameters"]] == ["TSH", "Free T4"]
    assert all(p["extraction_status"] == "complete" for p in r_b["parameters"])

    # C. Digit-starting, hyphenated, and bulleted parameter names + distinct section contexts (Urinalysis vs Serum Chemistry)
    d_c = Document()
    d_c.add_paragraph("• 25-OH Vitamin D: 34 ng/mL (30 - 100)")
    d_c.add_paragraph("1. Anti-HBs: >200 mIU/mL (>=10)")
    d_c.add_paragraph("- D-Dimer: 210 ng/mL (<500)")
    d_c.add_paragraph("2) C-Reactive Protein: 3.1 mg/L (<5)")
    d_c.add_paragraph("Urinalysis")
    d_c.add_paragraph("Glucose: Negative (Normal: Negative)")
    d_c.add_paragraph("Biochemistry")
    d_c.add_paragraph("Glucose: 92 mg/dL (70 - 99)")
    r_c = client.post(
        "/api/reports/upload",
        files={"file": ("diverse_bullets_sections.docx", _to_bytes(d_c), DOCX_MIME)},
    ).json()
    assert r_c["parameter_count"] == 6, r_c["parameters"]
    assert r_c["ambiguous_count"] == 0, r_c["warnings"]
    assert r_c["complete_count"] == 6
    assert [p["parameter"] for p in r_c["parameters"]] == [
        "25-OH Vitamin D",
        "Anti-HBs",
        "D-Dimer",
        "C-Reactive Protein",
        "Glucose",
        "Glucose",
    ]


def test_dotted_abbreviated_headers_unmapped_column_inference_and_empty_results():
    """Verify dotted/abbreviated headers (REF.RANGE, OBS.VALUE, B.R.I.), spaced units, and empty RESULT/FLAG rows."""
    # 1. Exact 3-table layout with empty RESULT and FLAG cells, units like cells/cu mm & 10³/µL, and REF.RANGE header
    d = Document()
    t1 = d.add_table(rows=6, cols=2)
    for i, (k, v) in enumerate([
        ("Patient Name", "Regression Patient"),
        ("Age", "35"),
        ("Sex", "M"),
        ("Patient ID", "P-101"),
        ("Referred By", "Dr. A"),
        ("Lab ID", "L-22"),
    ]):
        t1.cell(i, 0).text = k
        t1.cell(i, 1).text = v

    t2 = d.add_table(rows=5, cols=2)
    for i, (k, v) in enumerate([
        ("Report ID", "RPT-55"),
        ("Collection Date", "2026-12-08"),
        ("Report Date", "2026-12-08"),
        ("Specimen", "EDTA Blood"),
        ("Report Status", "Final"),
    ]):
        t2.cell(i, 0).text = k
        t2.cell(i, 1).text = v

    t3 = d.add_table(rows=14, cols=5)
    for c_i, h in enumerate(["PARAMETER", "RESULT", "UNIT", "REF.RANGE", "FLAG"]):
        t3.cell(0, c_i).text = h
    cbc_rows = [
        ("Hemoglobin", "", "g/dL", "13.5–17.5", ""),
        ("RBC", "", "million/µL", "4.5–5.9", ""),
        ("WBC", "", "cells/cu mm", "4–10", ""),
        ("Platelet Count", "", "10³/µL", "150–450", ""),
        ("Hematocrit", "", "%", "41–50", ""),
        ("MCV", "", "fL", "80–100", ""),
        ("MCH", "", "pg", "27–33", ""),
        ("MCHC", "", "g/dL", "32–36", ""),
        ("RDW", "", "%", "11.5–14.5", ""),
        ("Neutrophils", "", "%", "40–70", ""),
        ("Lymphocytes", "", "%", "20–40", ""),
        ("Monocytes", "", "%", "2–8", ""),
        ("Eosinophils", "", "%", "1–4", ""),
    ]
    for r_i, row in enumerate(cbc_rows, start=1):
        for c_i, val in enumerate(row):
            t3.cell(r_i, c_i).text = val

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("cbc_regression.docx", _to_bytes(d), DOCX_MIME)},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["report_type"] == "laboratory_parameters"
    assert body["narrative_findings"] == []
    assert body["metadata"]["fields"]["patient_name"] == "Regression Patient"
    assert any("missing observed values" in w.lower() for w in body["warnings"])
    assert body["parameter_count"] == 13
    assert body["partial_count"] == 13
    assert body["complete_count"] == 0
    assert body["ambiguous_count"] == 0
    assert body["failed_count"] == 0
    for idx, (exp_param, _, exp_unit, exp_range, _) in enumerate(cbc_rows):
        rec = body["parameters"][idx]
        assert rec["parameter"] == exp_param
        assert rec["value"] is None
        assert rec["unit"] == exp_unit
        assert rec["reference_range"] == exp_range
        assert rec["result_flag"] is None
        assert rec["extraction_status"] == "partial"

    # 2. Unseen header names ("B.R.I.", "U.O.M.", "Measured_Value") inferred safely from content & dot-folding
    d2 = Document()
    tu = d2.add_table(rows=3, cols=4)
    for c_i, h in enumerate(["Test_Name", "OBS.VALUE", "U.O.M.", "B.R.I."]):
        tu.cell(0, c_i).text = h
    for c_i, val in enumerate(["Serum Calcium", "9.5", "mg/dL", "8.5 - 10.5"]):
        tu.cell(1, c_i).text = val
    for c_i, val in enumerate(["Serum Phosphorus", "3.8", "mg/dL", "2.5 - 4.5"]):
        tu.cell(2, c_i).text = val

    r2 = client.post(
        "/api/reports/upload",
        files={"file": ("unseen_headers_bri.docx", _to_bytes(d2), DOCX_MIME)},
    ).json()
    assert r2["parameter_count"] == 2
    assert r2["complete_count"] == 2
    assert r2["parameters"][0]["reference_range"] == "8.5 - 10.5"
    assert r2["parameters"][1]["reference_range"] == "2.5 - 4.5"


def test_original_cbc_report_format_fixture():
    """Verify exact extraction against the real cbc-report-format(1).docx fixture placed in tests/fixtures."""
    fixture_path = Path(__file__).resolve().parent / "fixtures" / "cbc-report-format(1).docx"
    assert fixture_path.exists()

    expected = [
        ("Hemoglobin", "g/dL", "13.5 – 17.5"),
        ("Red Blood Cell Count", "million/µL", "4.5 - 5.9"),
        ("Total Leukocyte Count", "cells/cu mm", "4 - 10"),
        ("Platelet Count", "10^3/µL", "150 - 450"),
        ("Hematocrit", "%", "41 - 50"),
        ("Mean corpuscular Volume", "fL", "80 - 100"),
        ("Mean corpuscular Hemoglobin", "pg", "27 - 33"),
        ("Mean corpuscular Hemoglobin Concentration", "g/dL", "32 - 36"),
        ("Neutrophils %", "%", "40 - 70"),
        ("Lymphocytes %", "%", "20 - 45"),
        ("Monocytes %", "%", "2 - 10"),
        ("Eosinophils %", "%", "1 - 6"),
        ("Basophils %", "%", "0 - 1"),
    ]

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("cbc-report-format(1).docx", fixture_path.read_bytes(), DOCX_MIME)},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["report_type"] == "laboratory_parameters"
    assert body["narrative_findings"] == []
    assert body["metadata"]["fields"] == {}
    assert any("missing observed values" in w.lower() for w in body["warnings"])
    assert body["parameter_count"] == 13
    assert body["complete_count"] == 0
    assert body["partial_count"] == 13
    assert body["ambiguous_count"] == 0
    assert body["failed_count"] == 0
    assert body["document_structure"]["table_count"] == 3
    assert body["document_structure"]["text_box_count"] == 2
    assert body["document_structure"]["has_images"] is True

    for idx, (exp_param, exp_unit, exp_range) in enumerate(expected):
        rec = body["parameters"][idx]
        assert rec["parameter"] == exp_param
        assert rec["value"] is None
        assert rec["unit"] == exp_unit
        assert rec["reference_range"] == exp_range
        assert rec["result_flag"] is None
        assert rec["extraction_status"] == "partial"


