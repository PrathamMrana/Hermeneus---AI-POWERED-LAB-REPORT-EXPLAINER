"""Generalized architecture & cross-department benchmark suite measuring precision, recall, reconciliation, and classification accuracy."""

from dataclasses import dataclass, field
import io
from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from tests.conftest import make_authenticated_client

client = make_authenticated_client("arch")
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@dataclass(frozen=True)
class GoldParam:
    parameter: str
    value: str | None
    unit: str | None
    reference_range: str | None
    result_flag: str | None = None
    expected_status: str | None = None


@dataclass(frozen=True)
class BenchmarkDoc:
    name: str
    payload: bytes
    expected_report_type: str
    expected_metadata: dict[str, str] = field(default_factory=dict)
    expected_params: list[GoldParam] = field(default_factory=list)
    expected_narrative_substrings: list[tuple[str, str]] = field(default_factory=list)  # (substring, status)
    min_reconciled_warnings: int = 0
    min_conflict_warnings: int = 0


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


def _build_architecture_benchmark() -> list[BenchmarkDoc]:
    docs: list[BenchmarkDoc] = []

    # Case A: Zero, negative values, no-space units, leading-slash units, titers, semi-quant grades, and qualitative 'None'
    d_a = Document()
    d_a.add_paragraph("Patient Name: Alpha General | Accession No: ACC-901")
    d_a.add_paragraph("Basophils: 0 % (0 - 1)")
    d_a.add_paragraph("Base Excess: -2.4 mEq/L (-2.0 - +2.0)")
    d_a.add_paragraph("WBC Count: 7,200/uL (4,000 - 11,000)")
    d_a.add_paragraph("Urine Pus Cells: 2 - 4 /HPF (0 - 5)")
    d_a.add_paragraph("Widal Anti-O Titer: 1:160 (< 1:80)")
    d_a.add_paragraph("Urine Protein: 2+ (Negative)")
    d_a.add_paragraph("Urine Ketones: None (Negative)")
    docs.append(
        BenchmarkDoc(
            name="A_clinical_notation_and_zero_preservation",
            payload=_to_bytes(d_a),
            expected_report_type="laboratory_parameters",
            expected_metadata={"patient_name": "Alpha General", "accession_number": "ACC-901"},
            expected_params=[
                GoldParam("Basophils", "0", "%", "0 - 1", None, "complete"),
                GoldParam("Base Excess", "-2.4", "mEq/L", "-2.0 - +2.0", None, "complete"),
                GoldParam("WBC Count", "7,200", "/uL", "4,000 - 11,000", None, "complete"),
                GoldParam("Urine Pus Cells", "2 - 4", "/HPF", "0 - 5", None, "complete"),
                GoldParam("Widal Anti-O Titer", "1:160", None, "< 1:80", None, "complete"),
                GoldParam("Urine Protein", "2+", None, "Negative", None, "complete"),
                GoldParam("Urine Ketones", "None", None, "Negative", None, "complete"),
            ],
        )
    )

    # Case B: Missing notations (Pending, Not Provided, Unavailable, Placeholder, Blank) preserved without fabrication
    d_b = Document()
    t_b = d_b.add_table(rows=4, cols=4)
    for r_i, row in enumerate([
        ["Test Name", "Result", "Unit", "Reference Range"],
        ["Vitamin D", "Pending", "ng/mL", "30 - 100"],
        ["Serum Magnesium", "____", "mg/dL", "1.7 - 2.3"],
        ["Folate", "Unavailable", "ng/mL", ">4.0"],
    ]):
        for c_i, v in enumerate(row):
            t_b.cell(r_i, c_i).text = v
    d_b.add_paragraph("Serum Zinc: Not Provided (60 - 120)")
    docs.append(
        BenchmarkDoc(
            name="B_missing_notations_without_fabrication",
            payload=_to_bytes(d_b),
            expected_report_type="laboratory_parameters",
            expected_params=[
                GoldParam("Vitamin D", None, "ng/mL", "30 - 100", None, "partial"),
                GoldParam("Serum Magnesium", None, "mg/dL", "1.7 - 2.3", None, "partial"),
                GoldParam("Folate", None, "ng/mL", ">4.0", None, "partial"),
                GoldParam("Serum Zinc", None, None, "60 - 120", None, "partial"),
            ],
        )
    )

    # Case C: Inline flags before AND after ranges + Unicode arrow flags + stacked unlabeled multi-line blocks
    d_c = Document()
    d_c.add_paragraph("TSH: 6.4 uIU/mL (0.4 - 4.2) (High)")
    d_c.add_paragraph("Serum Potassium: 5.9 mEq/L Critical High (3.5 - 5.1)")
    d_c.add_paragraph("Sodium: 128 mmol/L ↓ [135 - 145]")
    d_c.add_paragraph("Serum Creatinine\n1.1\nmg/dL\n0.7 - 1.3")
    d_c.add_paragraph("BUN\n18 mg/dL\n(7 - 20)")
    docs.append(
        BenchmarkDoc(
            name="C_flags_ordering_and_stacked_unlabeled",
            payload=_to_bytes(d_c),
            expected_report_type="laboratory_parameters",
            expected_params=[
                GoldParam("TSH", "6.4", "uIU/mL", "0.4 - 4.2", "High", "complete"),
                GoldParam("Serum Potassium", "5.9", "mEq/L", "3.5 - 5.1", "Critical High", "complete"),
                GoldParam("Sodium", "128", "mmol/L", "135 - 145", "↓", "complete"),
                GoldParam("Serum Creatinine", "1.1", "mg/dL", "0.7 - 1.3", None, "complete"),
                GoldParam("BUN", "18", "mg/dL", "7 - 20", None, "complete"),
            ],
        )
    )

    # Case D: Colon-spacer metadata table + colon-spacer lab table + two-up 2-group lab table + <w:sdt> in table cell
    d_d = Document()
    t_meta = d_d.add_table(rows=3, cols=3)
    for r_i, (k, sep, v) in enumerate([
        ("Patient Name", ":", "Spacer Case"),
        ("Specimen", ":", "Fasting Plasma"),
        ("Report Date", ":", "2026-12-08"),
    ]):
        t_meta.cell(r_i, 0).text = k
        t_meta.cell(r_i, 1).text = sep
        t_meta.cell(r_i, 2).text = v

    t_two_up = d_d.add_table(rows=2, cols=8)
    for c_i, h in enumerate(["Parameter", "Value", "Unit", "Range", "Parameter", "Value", "Unit", "Range"]):
        t_two_up.cell(0, c_i).text = h
    for c_i, v in enumerate(["ALT", "28", "U/L", "7 - 45", "AST", "31", "U/L", "8 - 40"]):
        t_two_up.cell(1, c_i).text = v

    t_sdt = d_d.add_table(rows=2, cols=5)
    for c_i, h in enumerate(["Test", ":", "Observed", "Unit", "Ref. Range"]):
        t_sdt.cell(0, c_i).text = h
    t_sdt.cell(1, 0).text = "Albumin"
    t_sdt.cell(1, 1).text = ":"
    # Put <w:sdt> content control inside table cell
    t_sdt.cell(1, 2)._tc.clear_content()
    t_sdt.cell(1, 2)._tc.append(
        parse_xml(f'<w:sdt {nsdecls("w")}><w:sdtContent><w:p><w:r><w:t>4.4</w:t></w:r></w:p></w:sdtContent></w:sdt>')
    )
    t_sdt.cell(1, 3).text = "g/dL"
    t_sdt.cell(1, 4).text = "3.5 - 5.0"

    docs.append(
        BenchmarkDoc(
            name="D_two_up_colon_spacer_and_sdt_table_cells",
            payload=_to_bytes(d_d),
            expected_report_type="laboratory_parameters",
            expected_metadata={
                "patient_name": "Spacer Case",
                "specimen": "Fasting Plasma",
                "report_date": "2026-12-08",
            },
            expected_params=[
                GoldParam("ALT", "28", "U/L", "7 - 45", None, "complete"),
                GoldParam("AST", "31", "U/L", "8 - 40", None, "complete"),
                GoldParam("Albumin", "4.4", "g/dL", "3.5 - 5.0", None, "complete"),
            ],
        )
    )

    # Case E: Non-lab cutoff legend table + descriptive histopathology narrative table + sparse vertically merged category lab table
    d_e = Document()
    d_e.add_paragraph("LIPID & PATHOLOGY SUMMARY")
    # Sparse vertically-merged category column in headerless table
    t_sparse = d_e.add_table(rows=2, cols=5)
    t_sparse.cell(0, 0).text = "Lipids"
    _set_vmerge(t_sparse.cell(0, 0), "restart")
    for c_i, v in enumerate(["Total Cholesterol", "188", "mg/dL", "<200"]):
        t_sparse.cell(0, c_i + 1).text = v
    _set_vmerge(t_sparse.cell(1, 0), None)
    for c_i, v in enumerate(["Triglycerides", "132", "mg/dL", "<150"]):
        t_sparse.cell(1, c_i + 1).text = v

    # Cutoff legend table (MUST NOT create fake patient ParameterRecords!)
    t_legend = d_e.add_table(rows=4, cols=2)
    for r_i, (cat, cutoff) in enumerate([
        ("Classification", "Total Cholesterol Cutoff"),
        ("Desirable", "<200 mg/dL"),
        ("Borderline High", "200 - 239 mg/dL"),
        ("High", ">=240 mg/dL"),
    ]):
        t_legend.cell(r_i, 0).text = cat
        t_legend.cell(r_i, 1).text = cutoff

    # Descriptive Histopathology narrative table (MUST go to narrative_findings, zero fake ParameterRecords)
    t_path = d_e.add_table(rows=3, cols=2)
    for r_i, (sec, desc) in enumerate([
        ("Section", "Findings"),
        ("Gross Examination", "Specimen consists of a 1.5 cm pale tan polypoid mucosal fragment."),
        ("Impression", "Tubular adenoma with low-grade dysplasia; surgical margins free of lesion."),
    ]):
        t_path.cell(r_i, 0).text = sec
        t_path.cell(r_i, 1).text = desc

    docs.append(
        BenchmarkDoc(
            name="E_nonlab_legends_narrative_tables_and_sparse_vmerge",
            payload=_to_bytes(d_e),
            expected_report_type="mixed_report",
            expected_params=[
                GoldParam("Total Cholesterol", "188", "mg/dL", "<200", None, "complete"),
                GoldParam("Triglycerides", "132", "mg/dL", "<150", None, "complete"),
            ],
            expected_narrative_substrings=[
                ("1.5 cm pale tan polypoid", "reported"),
                ("Tubular adenoma with low-grade dysplasia", "reported"),
            ],
        )
    )

    # Case F: Cross-section paragraph heading propagation, post-merge status upgrade, decimal equivalence, and 3-way conflict preservation
    d_f = Document()
    # 1. Serum Chemistry vs Urinalysis under paragraph headings above tables (must stay separate)
    d_f.add_paragraph("Biochemistry")
    t_bio = d_f.add_table(rows=2, cols=4)
    for c_i, h in enumerate(["Parameter", "Value", "Unit", "Reference Range"]):
        t_bio.cell(0, c_i).text = h
    for c_i, v in enumerate(["Glucose", "92", "mg/dL", "70 - 99"]):
        t_bio.cell(1, c_i).text = v

    d_f.add_paragraph("Urinalysis")
    t_ua = d_f.add_table(rows=2, cols=4)
    for c_i, h in enumerate(["Parameter", "Value", "Unit", "Reference Range"]):
        t_ua.cell(0, c_i).text = h
    for c_i, v in enumerate(["Glucose", "Negative", "-", "Negative"]):
        t_ua.cell(1, c_i).text = v

    # 2. Partial table row reconciled with sentence -> must upgrade from partial to complete!
    #    Equivalent decimal notation ("14.0" vs "14") and "to" range ("12 to 16") -> reconciles without conflict!
    d_f.add_paragraph("Hematology")
    t_comp = d_f.add_table(rows=4, cols=4)
    for c_i, h in enumerate(["Test", "Result", "Unit", "Reference Range"]):
        t_comp.cell(0, c_i).text = h
    for c_i, v in enumerate(["Ferritin", "120", "", ""]):
        t_comp.cell(1, c_i).text = v
    for c_i, v in enumerate(["Hemoglobin", "14.0", "g/dL", "12.0 - 16.0"]):
        t_comp.cell(2, c_i).text = v
    for c_i, v in enumerate(["CRP", "<5", "mg/L", "<10"]):
        t_comp.cell(3, c_i).text = v

    d_f.add_paragraph("Ferritin was measured at 120 ng/mL with a reference range of 30 - 300.")
    d_f.add_paragraph("Hemoglobin was reported as 14 g/dL with a laboratory reference range of 12.0 to 16.0.")
    # Inequality vs exact integer conflict ("<5" vs "5") + 3rd conflicting copy of Ferritin?
    # Keep CRP as explicit 2-way conflict so post-merge upgrade on Ferritin is tested cleanly AND conflict on CRP is tested cleanly!
    d_f.add_paragraph("CRP: 5 mg/L (<10)")

    docs.append(
        BenchmarkDoc(
            name="F_section_scoping_post_merge_upgrade_and_conflict",
            payload=_to_bytes(d_f),
            expected_report_type="laboratory_parameters",
            expected_params=[
                GoldParam("Glucose", "92", "mg/dL", "70 - 99", None, "complete"),
                GoldParam("Glucose", "Negative", None, "Negative", None, "complete"),
                GoldParam("Ferritin", "120", "ng/mL", "30 - 300", None, "complete"),
                GoldParam("Hemoglobin", "14.0", "g/dL", "12.0 - 16.0", None, "complete"),
                GoldParam("CRP", "<5", "mg/L", "<10", None, "ambiguous"),
                GoldParam("CRP", "5", "mg/L", "<10", None, "ambiguous"),
            ],
            min_reconciled_warnings=2,
            min_conflict_warnings=1,
        )
    )

    # Case G: 3-way conflict preservation (verifying seen_by_param mutation fix across 3 identical-param occurrences)
    d_g = Document()
    t_g = d_g.add_table(rows=2, cols=4)
    for c_i, h in enumerate(["Parameter", "Value", "Unit", "Range"]):
        t_g.cell(0, c_i).text = h
    for c_i, v in enumerate(["TSH", "2.4", "uIU/mL", "0.4 - 4.2"]):
        t_g.cell(1, c_i).text = v
    # Complementary duplicate 2 (matches 1) followed by conflicting 3rd entry
    d_g.add_paragraph("TSH: 2.4 uIU/mL (0.4 - 4.2)")
    d_g.add_paragraph("TSH: 8.9 uIU/mL (0.4 - 4.2)")
    docs.append(
        BenchmarkDoc(
            name="G_three_way_reconciliation_and_conflict",
            payload=_to_bytes(d_g),
            expected_report_type="laboratory_parameters",
            expected_params=[
                GoldParam("TSH", "2.4", "uIU/mL", "0.4 - 4.2", None, "ambiguous"),
                GoldParam("TSH", "8.9", "uIU/mL", "0.4 - 4.2", None, "ambiguous"),
            ],
            min_reconciled_warnings=1,
            min_conflict_warnings=1,
        )
    )

    return docs


def test_generalized_architecture_metrics_and_edge_cases():
    benchmark = _build_architecture_benchmark()

    tp_param = fp_param = fn_param = 0
    val_hits = val_total = 0
    unit_hits = unit_total = 0
    range_hits = range_total = 0
    flag_hits = flag_total = 0
    status_hits = status_total = 0
    meta_hits = meta_total = 0
    class_hits = class_total = 0
    recon_hits = recon_total = 0

    for doc in benchmark:
        resp = client.post(
            "/api/reports/upload",
            files={"file": (f"{doc.name}.docx", doc.payload, DOCX_MIME)},
        )
        assert resp.status_code == 200, f"{doc.name} returned {resp.status_code}: {resp.text}"
        body = resp.json()

        class_total += 1
        if body["report_type"] == doc.expected_report_type:
            class_hits += 1

        for mk, mv in doc.expected_metadata.items():
            meta_total += 1
            if body["metadata"]["fields"].get(mk) == mv:
                meta_hits += 1

        for substr, exp_status in doc.expected_narrative_substrings:
            assert any(
                substr in (nf.get("text") or "") and nf["status"] == exp_status
                for nf in body["narrative_findings"]
            ), f"{doc.name}: missing narrative ({substr}, {exp_status}) in {body['narrative_findings']}"

        if doc.min_reconciled_warnings > 0:
            recon_total += 1
            rec_cnt = sum(1 for w in body["warnings"] if "reconciled" in w.lower())
            if rec_cnt >= doc.min_reconciled_warnings:
                recon_hits += 1
        if doc.min_conflict_warnings > 0:
            recon_total += 1
            conf_cnt = sum(1 for w in body["warnings"] if "conflicting" in w.lower())
            if conf_cnt >= doc.min_conflict_warnings:
                recon_hits += 1

        actual = body["parameters"]
        assert len(actual) == len(doc.expected_params), (
            f"{doc.name}: expected {len(doc.expected_params)} params, got {len(actual)}: {actual}"
        )

        for gold, act in zip(doc.expected_params, actual):
            if act["parameter"] == gold.parameter:
                tp_param += 1
            else:
                fp_param += 1
                fn_param += 1

            val_total += 1
            if act["value"] == gold.value:
                val_hits += 1

            unit_total += 1
            if act["unit"] == gold.unit:
                unit_hits += 1

            range_total += 1
            if act["reference_range"] == gold.reference_range:
                range_hits += 1

            flag_total += 1
            if act["result_flag"] == gold.result_flag:
                flag_hits += 1

            if gold.expected_status is not None:
                status_total += 1
                if act["extraction_status"] == gold.expected_status:
                    status_hits += 1

        # Verify post-reconciliation Ferritin upgraded record has zero stale missing-field warnings
        if doc.name == "F_section_scoping_post_merge_upgrade_and_conflict":
            ferritin = next(p for p in actual if p["parameter"] == "Ferritin")
            assert ferritin["validation_warnings"] == []

    assert tp_param / (tp_param + fp_param) == 1.0
    assert tp_param / (tp_param + fn_param) == 1.0
    assert val_hits / val_total == 1.0
    assert unit_hits / unit_total == 1.0
    assert range_hits / range_total == 1.0
    assert flag_hits / flag_total == 1.0
    assert status_hits / status_total == 1.0
    assert meta_hits / meta_total == 1.0
    assert class_hits / class_total == 1.0
    assert recon_hits / recon_total == 1.0
