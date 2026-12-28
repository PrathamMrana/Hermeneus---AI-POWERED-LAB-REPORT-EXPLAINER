"""Comprehensive Phase-9 tests for Hermeneus Hybrid XAI Engine, boundary math, conflict detection, and progressive endpoints."""

import io
import time
from pathlib import Path
from docx import Document
from fastapi.testclient import TestClient

from app.main import app
from app.services.ai_providers import TELEMETRY_REGISTRY
from app.schemas.report import ParameterRecord
from app.services.xai_engine import evaluate_parameter_xai, parse_reference_interval

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _doc_bytes(builder_fn) -> bytes:
    d = Document()
    builder_fn(d)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def _xai_13_scenario_report(d: Document) -> None:
    d.add_paragraph("EXPLAINABLE AI COMPREHENSIVE VALIDATION REPORT")
    rows = [
        ["Parameter", "Result", "Unit", "Reference Interval", "Flag"],
        ["Hemoglobin (Hb)", "11.2", "g/dL", "12.0–15.5", "L"],
        ["RBC", "3.82", "10^6/uL", "3.90–5.10", ""],
        ["AST", "64", "U/L", "10 - 40", "H"],
        ["WBC", "6.5", "x10^9/L", "4.0 - 11.0", ""],
        ["CRP (One-Sided High)", "8.0", "mg/L", "<5", "H"],
        ["Estimated GFR", "74", "mL/min/1.73m2", "", ""],
        ["Specific Gravity", "1.020", "", "1.005 - 1.030", ""],
        ["Hepatitis B Screen", "Reactive", "", "Non-reactive", ""],
        ["Blasts Count", "0", "%", "0 - 1", ""],
        ["Base Excess", "-1.5", "mmol/L", "-2.0 - 2.0", ""],
        ["Conflict Analyte", "14.0", "mg/dL", "12.0 - 16.0", "L"],
        ["Pending Field", "", "mg/dL", "10 - 20", ""],
        ["Microscopy Equal Range", "0–2", "/HPF", "0–2", ""],
        ["Microscopy Above Range", "3–5", "/HPF", "0–2", ""],
        ["Microscopy Overlap", "1–3", "/HPF", "0–2", ""],
        ["Mismatched Units", "1", "mg/dL", "0.6 - 1.2 mmol/L", ""],
        ["Desirable Threshold", "188", "mg/dL", "Desirable: <200 mg/dL", ""],
    ]
    t = d.add_table(rows=len(rows), cols=5)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            t.cell(r_i, c_i).text = val

    # Duplicate parameter + Microbiology susceptibility separation
    d.add_paragraph("Duplicate confirmation: Hemoglobin (Hb) 11.2 g/dL (Ref: 12.0–15.5).")
    d.add_paragraph("MICROBIOLOGY CULTURE & SUSCEPTIBILITY")
    d.add_paragraph("Organism: Escherichia coli.")
    ab = d.add_table(rows=3, cols=5)
    for r_i, row in enumerate([
        ["S. No.", "Antibiotic", "MIC", "Interpretation", "Method"],
        ["1", "Nitrofurantoin", "<=16", "S", "MIC"],
        ["2", "Ciprofloxacin", ">=4", "R", "MIC"],
    ]):
        for c_i, val in enumerate(row):
            ab.cell(r_i, c_i).text = val


def test_deterministic_xai_math_conflicts_edge_cases_and_immediate_endpoint():
    TELEMETRY_REGISTRY.reset()
    client = TestClient(app)
    reg = client.post(
        "/api/auth/register",
        json={"full_name": "XAI Tester", "email": "xai.phase9@example.com", "password": "XaiPassword123!"},
    )
    assert reg.status_code == 201

    up = client.post(
        "/api/reports/upload",
        files={"file": ("xai_edge.docx", _doc_bytes(_xai_13_scenario_report), DOCX_MIME)},
    )
    assert up.status_code == 200
    rep = up.json()
    rid = rep["report_id"]

    # Immediate deterministic Layer-1 endpoint (<15ms typically, fast regardless)
    t0 = time.monotonic()
    xai_resp = client.get(f"/api/reports/{rid}/xai")
    xai_wall_ms = int((time.monotonic() - t0) * 1000)
    assert xai_resp.status_code == 200
    assert xai_wall_ms < 1000

    xai_data = xai_resp.json()
    by_name = {p["parameter"]: p for p in xai_data["parameters_xai"]}
    overview = xai_data["report_overview_xai"]

    # 1. Hemoglobin: 11.2 vs 12.0–15.5 -> -0.8 g/dL, 6.67% below lower limit + related RBC
    hb = by_name["Hemoglobin (Hb)"]
    assert hb["classification"] == "below_range"
    assert hb["calculation"]["limit_value"] == "12.0"
    assert hb["calculation"]["difference"] == "-0.8"
    assert hb["calculation"]["percentage_deviation"] == 6.67
    assert "12.0" in hb["calculation"]["formula"]
    assert "6.67%" in hb["calculation"]["percentage_deviation_label"]
    assert hb["range_indicator"]["zone"] == "below"
    assert any(rp["parameter"] == "RBC" for rp in hb["related_parameters"])

    # 2. RBC: 3.82 vs 3.90–5.10 without source flag -> calculated comparison
    rbc = by_name["RBC"]
    assert rbc["classification"] == "below_range"
    assert rbc["flag_source_type"] == "calculated"
    assert rbc["calculation"]["difference"] == "-0.08"
    assert rbc["calculation"]["percentage_deviation"] == 2.05

    # 3. Above range (AST: 64 vs 10–40 -> +24, 60.0%)
    ast = by_name["AST"]
    assert ast["classification"] == "above_range"
    assert ast["calculation"]["difference"] == "+24"
    assert ast["calculation"]["percentage_deviation"] == 60.0

    # 4. Within range (WBC: 6.5 vs 4.0–11.0) — uses boundary margins instead of misleading 0 / 0.00%
    wbc = by_name["WBC"]
    assert wbc["classification"] == "within_range"
    assert wbc["range_indicator"]["zone"] == "within"
    assert wbc["calculation"]["difference"] is None
    assert wbc["calculation"]["percentage_deviation"] is None
    assert wbc["calculation"]["boundary_margin"] == "2.5 / 4.5"

    # 5. One-sided interval (<5 vs 8.0)
    crp = by_name["CRP (One-Sided High)"]
    assert crp["classification"] == "above_range"
    assert crp["calculation"]["compared_boundary"] == "upper_threshold"
    assert crp["calculation"]["difference"] == "+3"
    assert crp["calculation"]["percentage_deviation"] == 60.0

    # 6. No printed reference range
    egfr = by_name["Estimated GFR"]
    assert egfr["classification"] == "range_unavailable"
    assert egfr["calculation"]["percentage_deviation"] is None
    assert any("no laboratory reference interval" in lim.lower() for lim in egfr["limitations"])

    # 7. Missing unit
    sg = by_name["Specific Gravity"]
    assert any("no measurement unit" in lim.lower() for lim in sg["limitations"])

    # 8. Qualitative
    hbs = by_name["Hepatitis B Screen"]
    assert hbs["classification"] == "qualitative_reported"
    assert hbs["calculation"]["percentage_deviation"] is None

    # 9 & 10. Zero (0 in 0-1) & negative (-1.5 in -2.0-2.0)
    assert by_name["Blasts Count"]["classification"] == "within_range"
    assert by_name["Base Excess"]["classification"] == "within_range"

    # 11. Flag conflict (14.0 inside 12.0-16.0 yet flag "L")
    conf = by_name["Conflict Analyte"]
    assert conf["flag_conflict"] is True
    assert conf["classification"] == "uncertain"
    assert conf["flag_source_type"] == "conflict"
    assert overview["uncertain_count"] == 2
    assert any("conflict" in lim.lower() for lim in conf["limitations"])

    # 12. Missing value never becomes zero
    pend = by_name["Pending Field"]
    assert pend["classification"] == "missing_value"
    assert "missing" in pend["why_classified_summary"].lower()

    # 13-17. Numeric ranges, overlap, unit mismatch, and labeled cutoff remain honest in API output.
    equal_range = by_name["Microscopy Equal Range"]
    assert equal_range["classification"] == "within_range"
    assert equal_range["range_indicator"]["kind"] == "observed_interval"
    assert equal_range["calculation"]["percentage_deviation"] is None

    above_range = by_name["Microscopy Above Range"]
    assert above_range["classification"] == "above_range"
    assert above_range["calculation"]["difference"] == "+1"
    assert above_range["calculation"]["percentage_deviation"] == 50.0

    overlap = by_name["Microscopy Overlap"]
    assert overlap["classification"] == "uncertain"
    assert overlap["calculation"]["percentage_deviation"] is None

    mismatched_units = by_name["Mismatched Units"]
    assert mismatched_units["classification"] == "range_unavailable"
    assert mismatched_units["calculation"]["percentage_deviation"] is None
    assert any("unit conversion" in item.lower() for item in mismatched_units["limitations"])

    desirable = by_name["Desirable Threshold"]
    assert desirable["classification"] == "range_unavailable"
    assert any("unsupported format" in item.lower() for item in desirable["limitations"])

    # Overview counts & separation
    assert overview["microbiology_entry_count"] == 2
    assert overview["flag_conflict_count"] == 1
    assert any("Conflict Analyte" == x["parameter"] for x in overview["source_flagged_items"])
    assert any("RBC" == x["parameter"] for x in overview["calculated_out_of_range_items"])
    assert len(overview["how_overview_was_generated"]) >= 4

    # Single-parameter explanation attaches XAI & explicit local-fallback transparency
    single_resp = client.post(f"/api/reports/{rid}/explain", json={"parameter": "Hemoglobin (Hb)"})
    assert single_resp.status_code == 200
    sbody = single_resp.json()
    assert sbody["provider_used"] == "local_deterministic"
    assert sbody["is_deterministic_fallback"] is True
    assert sbody["cache_status"] == "miss"
    assert sbody["explanation"]["parameters"][0]["xai"]["calculation"]["percentage_deviation"] == 6.67

    # Repeated /xai call now returns the cached parameter explanation immediately
    xai_cached = client.get(f"/api/reports/{rid}/xai").json()
    assert "hemoglobin (hb)" in xai_cached["cached_parameter_explanations"]


def test_qa03_fixture_xai_preserves_63_parameters_and_8_microbiology_entries():
    qa03_path = (
        Path(__file__).resolve().parent / "fixtures" / "qa03_synthetic_report.docx"
    )
    assert qa03_path.is_file(), f"Missing synthetic QA03 fixture at {qa03_path}"

    client = TestClient(app)
    reg = client.post(
        "/api/auth/register",
        json={"full_name": "QA03 XAI", "email": "qa03.xai@example.com", "password": "Qa03Password123!"},
    )
    assert reg.status_code == 201
    up = client.post(
        "/api/reports/upload",
        files={"file": ("qa03_xai.docx", qa03_path.read_bytes(), DOCX_MIME)},
    )
    assert up.status_code == 200
    rep = up.json()
    assert rep["parameter_count"] == 63
    assert sum(p["total_count"] for p in rep["antibiotic_sensitivity_panels"]) == 8

    xai = client.get(f"/api/reports/{rep['report_id']}/xai").json()
    assert xai["report_overview_xai"]["total_parameters"] == 63
    assert xai["report_overview_xai"]["microbiology_entry_count"] == 8
    hb = next(p for p in xai["parameters_xai"] if "haemoglobin" in p["parameter"].lower() and "11.2" == (p["calculation"]["observed_value"] or ""))
    assert hb["classification"] == "below_range"
    assert hb["calculation"]["difference"] == "-0.8"
    assert hb["calculation"]["percentage_deviation"] == 6.67


def test_classification_regression_matrix_for_boundaries_ranges_flags_and_units():
    def classify(
        name: str,
        value: str,
        reference_range: str,
        *,
        unit: str | None = "mg/dL",
        result_flag: str | None = None,
    ):
        record = ParameterRecord(
            parameter=name,
            value=value,
            unit=unit,
            reference_range=reference_range,
            result_flag=result_flag,
        )
        return evaluate_parameter_xai(record, [record])

    # Explicit two-sided ranges use inclusive endpoints.
    assert classify("Lower boundary", "12", "12 - 16").classification == "within_range"
    assert classify("Upper boundary", "16", "12 - 16").classification == "within_range"
    assert classify("Just below", "11.99", "12 - 16").classification == "below_range"
    assert classify("Just above", "16.01", "12 - 16").classification == "above_range"

    # Numeric result intervals are compared as intervals, not mistaken for qualitative text.
    same = classify("Microscopy range", "0–2", "0–2", unit="/HPF")
    assert same.classification == "within_range"
    assert same.calculation.percentage_deviation is None

    above = classify("Microscopy above", "3–5", "0–2", unit="/HPF")
    assert above.classification == "above_range"
    assert above.calculation.difference == "+1"
    assert above.calculation.percentage_deviation == 50.0

    overlapping = classify("Microscopy overlap", "1–3", "0–2", unit="/HPF")
    assert overlapping.classification == "uncertain"
    assert overlapping.calculation.percentage_deviation is None

    # A missing unit does not invalidate extraction or numeric comparisons; an explicit mismatch does.
    assert classify("No unit", "14", "12 - 16", unit=None).classification == "within_range"
    assert classify(
        "Matching explicit units", "1", "0.6 - 1.2 mg/dL", unit="mg/dL"
    ).classification == "within_range"
    unit_mismatch = classify(
        "Mismatched units", "1", "0.6 - 1.2 mmol/L", unit="mg/dL"
    )
    assert unit_mismatch.classification == "range_unavailable"
    assert unit_mismatch.calculation.percentage_deviation is None
    assert any("unit conversion" in limitation.lower() for limitation in unit_mismatch.limitations)

    # A contradictory source flag is surfaced without replacing the computed result with the flag direction.
    conflict = classify("Flag conflict", "14", "12 - 16", result_flag="L")
    assert conflict.classification == "uncertain"
    assert conflict.flag_conflict is True
    assert conflict.range_indicator.zone == "within"

    # Labeled and multi-band cutoffs are not treated as an ordinary reference interval.
    assert parse_reference_interval("Desirable: <200 mg/dL").kind == "unparsed"
    assert (
        classify("Labeled desirable cutoff", "188", "Desirable: <200 mg/dL").classification
        == "range_unavailable"
    )
    assert (
        parse_reference_interval(
            "Desirable: <200 | Borderline: 200-239 | High: >=240"
        ).kind
        == "unparsed"
    )
    assert (
        classify(
            "Stratified lipid cutoff",
            "188",
            "Desirable: <200 | Borderline: 200-239 | High: >=240",
        ).classification
        == "range_unavailable"
    )

    # One-sided within-range thresholds report exact boundary margin instead of fake 0 / 0.00% deviation.
    ldl = classify("LDL Cholesterol", "121", "<130", unit="mg/dL")
    assert ldl.classification == "within_range"
    assert ldl.calculation.compared_boundary == "upper_threshold"
    assert ldl.calculation.difference is None
    assert ldl.calculation.percentage_deviation is None
    assert ldl.calculation.percentage_deviation_label is None
    assert ldl.calculation.boundary_margin == "9"
    assert ldl.calculation.boundary_margin_label == "9 mg/dL below < 130"
    assert "9 mg/dL" in (ldl.calculation.formula or "")

    hdl = classify("HDL Cholesterol", "46", ">=40", unit="mg/dL")
    assert hdl.classification == "within_range"
    assert hdl.calculation.compared_boundary == "lower_threshold"
    assert hdl.calculation.difference is None
    assert hdl.calculation.percentage_deviation is None
    assert hdl.calculation.boundary_margin == "6"
    assert hdl.calculation.boundary_margin_label == "6 mg/dL above ≥ 40"
