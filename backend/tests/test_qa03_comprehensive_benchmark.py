"""Comprehensive self-contained regression benchmark matching multi-department laboratory report ground truth (QA-03)."""

import io
from docx import Document

from tests.conftest import make_authenticated_client

client = make_authenticated_client("qa03")

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _to_bytes(doc: Document) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


def _build_multi_department_report() -> Document:
    d = Document()
    d.add_paragraph("COMPREHENSIVE LABORATORY REPORT")
    d.add_paragraph("Multi-department extraction benchmark | Version QA-03")
    d.add_paragraph("PATIENT & REQUEST DETAILS", style="Heading 1")

    t_meta = d.add_table(rows=6, cols=4)
    meta_rows = [
        ["Field", "Value", "Field", "Value"],
        ["Patient Name", "MORGAN, CASE-QA-042", "Patient ID", "QA-042-771"],
        ["Age / Sex", "42 years / Female", "Accession No.", "NSD-2026-1208-042"],
        ["Referring Clinician", "Dr. A. Sample (fictional)", "Collection Date", "08-Dec-2026 07:35"],
        ["Received Date", "08-Dec-2026 08:10", "Report Date", "08-Dec-2026 14:25"],
        ["Specimen", "EDTA blood, serum, spot urine", "Report Status", "FINAL — synthetic benchmark"],
    ]
    for r_i, row in enumerate(meta_rows):
        for c_i, val in enumerate(row):
            t_meta.cell(r_i, c_i).text = val

    d.add_paragraph(
        "All identifiers and results in this document are fictional, created only for software extraction testing. "
        "This is not a medical record and must not be used for clinical decisions."
    )

    # 1. Haematology
    d.add_paragraph("1. HAEMATOLOGY — COMPLETE BLOOD COUNT (CBC)", style="Heading 1")
    d.add_paragraph(
        "Specimen: EDTA whole blood. Method: automated cell counter with differential analysis. Flags are reproduced as printed."
    )
    t_cbc = d.add_table(rows=16, cols=5)
    cbc_rows = [
        ["Parameter", "Result", "Unit", "Reference interval", "Flag"],
        ["Haemoglobin (Hb)", "11.2", "g/dL", "12.0–15.5", "L"],
        ["Red blood cell count (RBC)", "3.82", "10^6/µL", "3.90–5.10", "L"],
        ["Haematocrit (HCT / PCV)", "34.8", "%", "36.0–46.0", "L"],
        ["Mean corpuscular volume (MCV)", "91.1", "fL", "80.0–100.0", ""],
        ["Mean corpuscular haemoglobin (MCH)", "29.3", "pg", "27.0–33.0", ""],
        ["Mean corpuscular Hb concentration (MCHC)", "32.2", "g/dL", "31.5–35.5", ""],
        ["Red cell distribution width (RDW-CV)", "15.8", "%", "11.5–14.5", "H"],
        ["Total leukocyte count (WBC / TLC)", "12,400", "cells/µL", "4,000–11,000", "H"],
        ["Neutrophils", "78", "%", "40–75", "H"],
        ["Lymphocytes", "15", "%", "20–45", "L"],
        ["Monocytes", "5", "%", "2–10", ""],
        ["Eosinophils", "1.5", "%", "1–6", ""],
        ["Basophils", "0.5", "%", "0–2", ""],
        ["Platelet count", "2.48", "lakh/µL", "1.50–4.50", ""],
        ["Mean platelet volume (MPV)", "10.6", "fL", "7.0–12.0", ""],
    ]
    for r_i, row in enumerate(cbc_rows):
        for c_i, val in enumerate(row):
            t_cbc.cell(r_i, c_i).text = val

    d.add_paragraph(
        "Differential count note: Neutrophils 78%, lymphocytes 15%, monocytes 5%, eosinophils 1.5%, basophils 0.5%. "
        "Total = 100%. This sentence intentionally repeats table values to test duplicate reconciliation."
    )

    # 2. LFT
    d.add_paragraph("2. BIOCHEMISTRY — LIVER FUNCTION TEST (LFT)", style="Heading 1")
    d.add_paragraph("Liver profile (serum):")
    t_lft = d.add_table(rows=12, cols=5)
    lft_rows = [
        ["Analyte", "Observed value", "Unit", "Biological reference range", "Remark"],
        ["Alanine aminotransferase (ALT/SGPT)", "58", "U/L", "7–45", "H"],
        ["Aspartate aminotransferase (AST/SGOT)", "42", "U/L", "8–40", "H"],
        ["Alkaline phosphatase (ALP)", "112", "U/L", "40–129", "Within range"],
        ["Gamma-glutamyl transferase (GGT)", "36", "U/L", "9–48", "—"],
        ["Bilirubin, total", "1.3", "mg/dL", "0.2–1.2", "H"],
        ["Bilirubin, direct", "0.3", "mg/dL", "0.0–0.3", ""],
        ["Bilirubin, indirect", "1.0", "mg/dL", "0.1–0.9", "H"],
        ["Total protein", "7.1", "g/dL", "6.0–8.3", ""],
        ["Albumin", "4.0", "g/dL", "3.5–5.2", ""],
        ["Globulin", "3.1", "g/dL", "2.0–3.5", ""],
        ["Albumin/Globulin ratio (A:G)", "1.29", "ratio", "1.0–2.2", ""],
    ]
    for r_i, row in enumerate(lft_rows):
        for c_i, val in enumerate(row):
            t_lft.cell(r_i, c_i).text = val
    d.add_paragraph(
        "Interpretive comment: Mild elevations are flagged by the fictional laboratory rules above. "
        "This is source text, not AI-generated interpretation."
    )

    # 3. Renal Function & Electrolytes
    d.add_paragraph("3. RENAL FUNCTION & ELECTROLYTES", style="Heading 1")
    d.add_paragraph(
        "Serum urea: 34 mg/dL (reference 15–40 mg/dL). Blood urea nitrogen (BUN): 15.9 mg/dL; reference interval 7–20 mg/dL."
    )
    d.add_paragraph(
        "Serum creatinine was measured at 1.08 mg/dL; laboratory reference interval: 0.60–1.10 mg/dL. "
        "Estimated GFR (eGFR): 68 mL/min/1.73 m². No reference interval is printed for eGFR."
    )
    d.add_paragraph("Uric acid — Result: 6.8 mg/dL; Reference range: 2.6–6.0 mg/dL; Flag: HIGH.")
    t_elec = d.add_table(rows=5, cols=4)
    elec_rows = [
        ["Electrolyte", "Result", "Unit", "Reference range"],
        ["Sodium (Na+)", "139", "mmol/L", "135–145"],
        ["Potassium (K+)", "4.2", "mmol/L", "3.5–5.1"],
        ["Chloride (Cl−)", "103", "mmol/L", "98–107"],
        ["Bicarbonate (HCO3−)", "23", "mmol/L", "22–29"],
    ]
    for r_i, row in enumerate(elec_rows):
        for c_i, val in enumerate(row):
            t_elec.cell(r_i, c_i).text = val

    # 4. Endocrinology
    d.add_paragraph("4. ENDOCRINOLOGY — THYROID PROFILE", style="Heading 1")
    t_thy = d.add_table(rows=4, cols=4)
    thy_rows = [
        ["TEST / COMPONENT", "VALUE", "UNITS", "BIO. REF. INTERVAL"],
        ["T3 (Total Triiodothyronine)", "1.18", "ng/mL", "0.80–2.00"],
        ["T4 (Total Thyroxine)", "7.6", "µg/dL", "5.1–14.1"],
        ["TSH — Ultrasensitive", "5.9", "µIU/mL", "0.40–4.50"],
    ]
    for r_i, row in enumerate(thy_rows):
        for c_i, val in enumerate(row):
            t_thy.cell(r_i, c_i).text = val
    d.add_paragraph(
        "Comment: TSH measured by chemiluminescent immunoassay. Age-specific and pregnancy-specific intervals are not supplied."
    )

    # 5. Clinical Pathology — Urine Routine & Microscopy
    d.add_paragraph("5. CLINICAL PATHOLOGY — URINE ROUTINE & MICROSCOPY", style="Heading 1")
    d.add_paragraph("Macroscopic examination")
    t_umac = d.add_table(rows=5, cols=3)
    for r_i, row in enumerate([
        ["Property", "Observed", "Reference / expected description"],
        ["Colour", "Pale yellow", "Pale yellow"],
        ["Appearance", "Slightly hazy", "Clear"],
        ["Specific gravity", "1.020", "1.005–1.030"],
        ["pH", "6.0", "4.5–8.0"],
    ]):
        for c_i, val in enumerate(row):
            t_umac.cell(r_i, c_i).text = val

    d.add_paragraph("Chemical examination")
    for line in [
        "Protein: Trace (expected: Negative).",
        "Glucose: Nil (expected: Negative).",
        "Ketones: Negative.",
        "Bilirubin: Negative.",
        "Blood: 1+ (expected: Negative).",
        "Nitrite: Positive.",
        "Leukocyte esterase: 2+.",
    ]:
        d.add_paragraph(line)

    d.add_paragraph("Microscopic examination")
    t_umic = d.add_table(rows=8, cols=4)
    for r_i, row in enumerate([
        ["Component", "Finding", "Unit / notation", "Lab comment"],
        ["Pus cells", "12–15", "/ HPF", "Above stated expected 0–5"],
        ["Red blood cells", "3–5", "/ HPF", "Expected 0–2"],
        ["Epithelial cells", "4–6", "/ HPF", "—"],
        ["Casts", "Not seen", "/ LPF", "—"],
        ["Crystals", "Calcium oxalate — few", "", "Present"],
        ["Bacteria", "Moderate", "", "Observed"],
        ["Yeast cells", "Not seen", "", ""],
    ]):
        for c_i, val in enumerate(row):
            t_umic.cell(r_i, c_i).text = val

    # 6. Microbiology
    d.add_paragraph("6. MICROBIOLOGY — URINE CULTURE & ANTIBIOTIC SUSCEPTIBILITY", style="Heading 1")
    d.add_paragraph(
        "Specimen: Midstream urine. Collection date: 08-Dec-2026. Culture method: semi-quantitative culture. Incubation: 35–37°C for 18–24 hours."
    )
    d.add_paragraph("Organism isolated: Escherichia coli (E. coli).")
    d.add_paragraph("Colony count: ≥100,000 CFU/mL (1.0 × 10^5 CFU/mL).")
    d.add_paragraph("Culture status: Growth detected. Susceptibility values below are fictional test data.")

    t_sus = d.add_table(rows=9, cols=5)
    for r_i, row in enumerate([
        ["S. No.", "Antimicrobial agent", "MIC (µg/mL)", "Interpretation", "Method"],
        ["1", "Amoxicillin / clavulanate", "8/4", "S", "Broth microdilution"],
        ["2", "Ampicillin", "≥32", "R", "Broth microdilution"],
        ["3", "Ceftriaxone", "≤1", "S", "Broth microdilution"],
        ["4", "Ciprofloxacin", "0.5", "I", "Broth microdilution"],
        ["5", "Gentamicin", "≤2", "S", "Broth microdilution"],
        ["6", "Nitrofurantoin", "≤16", "S", "Broth microdilution"],
        ["7", "Trimethoprim / sulfamethoxazole", "≥4/76", "R", "Broth microdilution"],
        ["8", "Meropenem", "≤0.25", "S", "Broth microdilution"],
    ]):
        for c_i, val in enumerate(row):
            t_sus.cell(r_i, c_i).text = val

    d.add_paragraph(
        "Susceptibility legend: S = susceptible; I = intermediate; R = resistant. "
        "Preserve as reported; do not infer treatment recommendations."
    )
    d.add_paragraph(
        "Anaerobic culture result: ____________________. "
        "This field is intentionally blank; do not interpret it as a negative result."
    )

    # 7. Narrative-only addendum
    d.add_paragraph("7. NARRATIVE-ONLY ADDENDUM", style="Heading 1")
    d.add_paragraph(
        "The following text is intentionally not formatted as a table. "
        "Extract each analyte, result, unit and range only where explicitly stated."
    )
    d.add_paragraph(
        "Fasting plasma glucose was 108 mg/dL. The laboratory reference interval printed beside this test is 70–99 mg/dL. "
        "The report does not include a flag for this measurement."
    )
    d.add_paragraph(
        "Glycated haemoglobin (HbA1c) measured 5.9 percent; estimated average glucose (eAG) was 123 mg/dL. "
        "Reference interval for HbA1c: 4.0–5.6%."
    )
    d.add_paragraph(
        "Vitamin B12: 248 pg/mL (reference 200–900 pg/mL). "
        "25-OH Vitamin D: 18.4 ng/mL; reference interval 30–100 ng/mL; laboratory flag LOW."
    )
    d.add_paragraph("Ferritin = 18 ng/mL; reference interval 15–150 ng/mL. The report does not state a result flag.")
    d.add_paragraph("C-reactive protein (CRP), quantitative: 7.2 mg/L. Reference range: less than 5 mg/L. Flag: H.")
    d.add_paragraph(
        "Pre-printed instruction, not a patient result: 'Correlate clinically and repeat testing if advised by the treating clinician.'"
    )

    # 8. Mixed completeness
    d.add_paragraph("8. SPECIMEN / ADMINISTRATIVE FIELDS — MIXED COMPLETENESS", style="Heading 1")
    t_adm = d.add_table(rows=7, cols=3)
    for r_i, row in enumerate([
        ["Field", "Recorded content", "Extraction expectation"],
        ["Fasting status", "Fasting — 10 hours", "Populated metadata"],
        ["Medication history", "Not provided", "Explicit missing/not provided"],
        ["Clinical history", "", "Blank; do not infer"],
        ["Sample integrity", "Acceptable", "Populated narrative"],
        ["Repeat sample required", "No", "Explicit reported value"],
        ["Pathologist note", "________________________", "Placeholder, not a finding"],
    ]):
        for c_i, val in enumerate(row):
            t_adm.cell(r_i, c_i).text = val

    # 9. End
    d.add_paragraph("9. END OF REPORT", style="Heading 1")
    d.add_paragraph("End of synthetic report. Authorized signatory: Dr. Sample, MD (fictional).")
    d.add_paragraph(
        "Fixture design: mixed tables and paragraphs, multiple departments, repeated values, abbreviations, "
        "varied units, flags, blank fields and placeholders. Expected extraction must preserve source values and "
        "provenance without adding clinical interpretation."
    )
    return d


def test_qa03_multi_department_field_by_field_ground_truth():
    doc = _build_multi_department_report()
    resp = client.post(
        "/api/reports/upload",
        files={"file": ("qa03_benchmark.docx", _to_bytes(doc), DOCX_MIME)},
    )
    assert resp.status_code == 200
    body = resp.json()

    assert body["report_type"] == "mixed_report"
    assert body["parameter_count"] == 63
    assert body["complete_count"] == 50
    assert body["partial_count"] == 13
    assert body["ambiguous_count"] == 0
    assert body["failed_count"] == 0

    # Metadata completeness & anti-pollution check
    meta = body["metadata"]["fields"]
    assert meta["patient_name"] == "MORGAN, CASE-QA-042"
    assert meta["patient_id"] == "QA-042-771"
    assert meta["age_sex"] == "42 years / Female"
    assert meta["accession_number"] == "NSD-2026-1208-042"
    assert meta["referred_by"] == "Dr. A. Sample (fictional)"
    assert meta["fasting_status"] == "Fasting — 10 hours"
    assert "laboratory_name" not in meta

    # Ground truth across all 63 distinct analytes (name -> (value, unit, ref, flag))
    by_name = {p["parameter"]: p for p in body["parameters"]}
    assert len(by_name) == 63

    expected_subset = {
        "Haemoglobin (Hb)": ("11.2", "g/dL", "12.0–15.5", "L"),
        "Total leukocyte count (WBC / TLC)": ("12,400", "cells/µL", "4,000–11,000", "H"),
        "Alanine aminotransferase (ALT/SGPT)": ("58", "U/L", "7–45", "H"),
        "Gamma-glutamyl transferase (GGT)": ("36", "U/L", "9–48", None),
        "Serum urea": ("34", "mg/dL", "15–40 mg/dL", None),
        "Blood urea nitrogen (BUN)": ("15.9", "mg/dL", "7–20 mg/dL", None),
        "Serum creatinine": ("1.08", "mg/dL", "0.60–1.10 mg/dL", None),
        "Estimated GFR (eGFR)": ("68", "mL/min/1.73 m²", None, None),
        "Uric acid": ("6.8", "mg/dL", "2.6–6.0 mg/dL", "HIGH"),
        "TSH — Ultrasensitive": ("5.9", "µIU/mL", "0.40–4.50", None),
        "Colour": ("Pale yellow", None, "Pale yellow", None),
        "Appearance": ("Slightly hazy", None, "Clear", None),
        "Protein": ("Trace", None, "Negative", None),
        "Glucose": ("Nil", None, "Negative", None),
        "Ketones": ("Negative", None, None, None),
        "Blood": ("1+", None, "Negative", None),
        "Nitrite": ("Positive", None, None, None),
        "Leukocyte esterase": ("2+", None, None, None),
        "Pus cells": ("12–15", "/ HPF", "0–5", None),
        "Red blood cells": ("3–5", "/ HPF", "0–2", None),
        "Crystals": ("Calcium oxalate — few", None, None, None),
        "Bacteria": ("Moderate", None, None, None),
        "Fasting plasma glucose": ("108", "mg/dL", "70–99 mg/dL", None),
        "Glycated haemoglobin (HbA1c)": ("5.9", "percent", "4.0–5.6%", None),
        "estimated average glucose (eAG)": ("123", "mg/dL", None, None),
        "Vitamin B12": ("248", "pg/mL", "200–900 pg/mL", None),
        "25-OH Vitamin D": ("18.4", "ng/mL", "30–100 ng/mL", "LOW"),
        "Ferritin": ("18", "ng/mL", "15–150 ng/mL", None),
        "C-reactive protein (CRP), quantitative": ("7.2", "mg/L", "less than 5 mg/L", "H"),
    }
    for param, exp in expected_subset.items():
        rec = by_name[param]
        assert (rec["value"], rec["unit"], rec["reference_range"], rec["result_flag"]) == exp

    # Descriptive laboratory comments preserved separately from values & reference ranges
    assert by_name["Pus cells"]["remarks"] == "Above stated expected 0–5"
    assert by_name["Red blood cells"]["remarks"] == "Expected 0–2"
    assert by_name["Crystals"]["remarks"] == "Present"
    assert by_name["Bacteria"]["remarks"] == "Observed"
    assert by_name["Epithelial cells"]["remarks"] is None
    assert by_name["Alkaline phosphatase (ALP)"]["result_flag"] == "Within range"

    # Differential count duplicate reconciliation
    for diff_param in ("Neutrophils", "Lymphocytes", "Monocytes", "Eosinophils", "Basophils"):
        assert any(diff_param.lower() in w.lower() and "reconciled" in w.lower() for w in body["warnings"])

    # Susceptibility panel + MIC + microbiology specimen scoping + method
    assert len(body["antibiotic_sensitivity_panels"]) == 1
    panel = body["antibiotic_sensitivity_panels"][0]
    assert panel["organism"] == "Escherichia coli (E. coli)"
    assert panel["sample_type"] == "Midstream urine"
    assert panel["total_count"] == 8
    assert panel["reported_count"] == 8
    assert panel["missing_count"] == 0
    assert [(e["antibiotic"], e["mic"], e["sensitivity"], e["method"]) for e in panel["entries"]] == [
        ("Amoxicillin / clavulanate", "8/4", "S", "Broth microdilution"),
        ("Ampicillin", "≥32", "R", "Broth microdilution"),
        ("Ceftriaxone", "≤1", "S", "Broth microdilution"),
        ("Ciprofloxacin", "0.5", "I", "Broth microdilution"),
        ("Gentamicin", "≤2", "S", "Broth microdilution"),
        ("Nitrofurantoin", "≤16", "S", "Broth microdilution"),
        ("Trimethoprim / sulfamethoxazole", "≥4/76", "R", "Broth microdilution"),
        ("Meropenem", "≤0.25", "S", "Broth microdilution"),
    ]

    # Narrative / missing / placeholder / boilerplate separation
    nfs = body["narrative_findings"]
    assert any(nf["label"] == "Medication history" and nf["status"] == "missing_value" and nf["text"] is None for nf in nfs)
    assert any(nf["label"] == "Pathologist note" and nf["status"] == "template_placeholder" for nf in nfs)
    assert any(nf["label"] == "Anaerobic culture result" and nf["status"] == "template_placeholder" for nf in nfs)
    assert any(nf["label"] == "Culture status" and nf["status"] == "reported" and nf["text"] == "Growth detected" for nf in nfs)
    # Boilerplate must never leak into patient clinical findings ("reported")
    assert not any(
        nf["status"] == "reported"
        and any(
            bad in (nf["text"] or "").lower()
            for bad in ("fictional", "correlate clinically", "susceptibility legend", "fixture design", "expected extraction")
        )
        for nf in nfs
    )


def test_populated_synthetic_report_51_parameters_accuracy():
    d = Document()
    d.add_paragraph("NORTHSTAR DIAGNOSTICS — SYNTHETIC QA REPORT")
    d.add_paragraph("FICTIONAL DATA • GENERATED FOR SOFTWARE TESTING • NOT A REAL MEDICAL RECORD")
    d.add_paragraph("Report Information")
    t0 = d.add_table(rows=5, cols=4)
    for r_i, r in enumerate([
        ["Test Patient", "SYNTHETIC SUBJECT 001", "Test ID", "QA-SYN-2026-1208"],
        ["Age / Sex", "38 years / F (fictional)", "Accession", "NSD-QA-1208-001"],
        ["Specimen", "Serum and EDTA whole blood", "Collected", "08-Dec-2026 08:15"],
        ["Received", "08-Dec-2026 09:05", "Reported", "08-Dec-2026 12:40"],
        ["Ordering Unit", "Synthetic QA Clinic", "Fasting", "Yes — 10 hours"],
    ]):
        for c_i, v in enumerate(r):
            t0.cell(r_i, c_i).text = v

    d.add_paragraph("1. Complete Blood Count (CBC)")
    t1 = d.add_table(rows=15, cols=5)
    for r_i, r in enumerate([
        ["Parameter", "Result", "Unit", "Reference Interval", "Flag"],
        ["Hemoglobin", "13.8", "g/dL", "12.0 – 15.5", "—"],
        ["RBC Count", "4.62", "million/µL", "3.80 – 5.20", "—"],
        ["Hematocrit", "41.2", "%", "36.0 – 46.0", "—"],
        ["MCV", "89.2", "fL", "80.0 – 100.0", "—"],
        ["MCH", "29.9", "pg", "27.0 – 33.0", "—"],
        ["MCHC", "33.5", "g/dL", "32.0 – 36.0", "—"],
        ["RDW-CV", "13.1", "%", "11.5 – 14.5", "—"],
        ["Total WBC Count", "7,200", "/µL", "4,000 – 11,000", "—"],
        ["Neutrophils", "58", "%", "40 – 75", "—"],
        ["Lymphocytes", "32", "%", "20 – 45", "—"],
        ["Monocytes", "6", "%", "2 – 10", "—"],
        ["Eosinophils", "3", "%", "1 – 6", "—"],
        ["Basophils", "1", "%", "0 – 2", "—"],
        ["Platelet Count", "2.48", "lakh/µL", "1.50 – 4.50", "—"],
    ]):
        for c_i, v in enumerate(r):
            t1.cell(r_i, c_i).text = v

    d.add_paragraph("2. Biochemistry — Serum")
    t2 = d.add_table(rows=10, cols=5)
    for r_i, r in enumerate([
        ["Test / Component", "Observed Value", "Units", "Biological Reference Range", "Remark"],
        ["Fasting Plasma Glucose", "96", "mg/dL", "70 – 99", "—"],
        ["Urea", "28", "mg/dL", "15 – 40", "—"],
        ["Blood Urea Nitrogen (BUN)", "13.1", "mg/dL", "7 – 20", "—"],
        ["Creatinine", "0.84", "mg/dL", "0.60 – 1.10", "—"],
        ["Uric Acid", "4.8", "mg/dL", "2.6 – 6.0", "—"],
        ["Sodium", "139", "mmol/L", "135 – 145", "—"],
        ["Potassium", "4.2", "mmol/L", "3.5 – 5.1", "—"],
        ["Chloride", "103", "mmol/L", "98 – 107", "—"],
        ["Calcium", "9.3", "mg/dL", "8.6 – 10.2", "—"],
    ]):
        for c_i, v in enumerate(r):
            t2.cell(r_i, c_i).text = v

    d.add_paragraph("3. Liver Function Panel")
    t3 = d.add_table(rows=10, cols=5)
    for r_i, r in enumerate([
        ["Analyte", "Value", "Unit", "Reference Range", "Flag"],
        ["Total Bilirubin", "0.8", "mg/dL", "0.2 – 1.2", "—"],
        ["Direct Bilirubin", "0.2", "mg/dL", "0.0 – 0.3", "—"],
        ["Indirect Bilirubin", "0.6", "mg/dL", "0.2 – 0.9", "—"],
        ["AST (SGOT)", "24", "U/L", "10 – 40", "—"],
        ["ALT (SGPT)", "21", "U/L", "7 – 56", "—"],
        ["Alkaline Phosphatase", "82", "U/L", "44 – 147", "—"],
        ["Total Protein", "7.1", "g/dL", "6.0 – 8.3", "—"],
        ["Albumin", "4.3", "g/dL", "3.5 – 5.0", "—"],
        ["Globulin", "2.8", "g/dL", "2.0 – 3.5", "—"],
    ]):
        for c_i, v in enumerate(r):
            t3.cell(r_i, c_i).text = v

    d.add_paragraph("4. Thyroid Profile")
    t4 = d.add_table(rows=4, cols=5)
    for r_i, r in enumerate([
        ["Investigation", "Result", "Unit", "Reference Interval", "Flag"],
        ["T3, Total", "112", "ng/dL", "80 – 200", "—"],
        ["T4, Total", "7.8", "µg/dL", "5.1 – 11.9", "—"],
        ["TSH", "2.14", "µIU/mL", "0.40 – 4.50", "—"],
    ]):
        for c_i, v in enumerate(r):
            t4.cell(r_i, c_i).text = v

    d.add_paragraph("5. Urine Routine Examination")
    d.add_paragraph("Macroscopic examination")
    t5a = d.add_table(rows=5, cols=3)
    for r_i, r in enumerate([
        ["Property", "Observed", "Reference / Expected"],
        ["Colour", "Pale yellow", "Yellow"],
        ["Appearance", "Clear", "Clear"],
        ["Specific Gravity", "1.020", "1.005 – 1.030"],
        ["pH", "6.0", "5.0 – 8.0"],
    ]):
        for c_i, v in enumerate(r):
            t5a.cell(r_i, c_i).text = v

    d.add_paragraph("Microscopic examination")
    t5b = d.add_table(rows=7, cols=3)
    for r_i, r in enumerate([
        ["Parameter", "Finding", "Unit / Reference"],
        ["Pus Cells", "2–4", "/HPF; 0–5"],
        ["RBC", "0–1", "/HPF; 0–2"],
        ["Epithelial Cells", "Few", "/HPF"],
        ["Casts", "Not Seen", "Not Seen"],
        ["Crystals", "Nil", "Nil"],
        ["Bacteria", "Not Detected", "Not Detected"],
    ]):
        for c_i, v in enumerate(r):
            t5b.cell(r_i, c_i).text = v

    d.add_paragraph("6. Additional Tests — Narrative Results")
    d.add_paragraph(
        "Glycated haemoglobin (HbA1c) was measured at 5.4 % (reference interval 4.0–5.6 %). "
        "The calculated estimated average glucose (eAG) is 108 mg/dL. "
        "Vitamin B12: 420 pg/mL; laboratory reference interval 200–900 pg/mL. "
        "25-OH Vitamin D: 32 ng/mL (reference interval 30–100 ng/mL). "
        "Serum ferritin measured 68 ng/mL, with a reference interval of 15–150 ng/mL. "
        "C-reactive protein (CRP) was 2.1 mg/L; reference value is less than 5 mg/L."
    )
    d.add_paragraph("7. Laboratory Comments and Administrative Notes")
    d.add_paragraph("Sample integrity: Acceptable. No visible haemolysis reported.")
    d.add_paragraph("Repeat sample required: No.")
    d.add_paragraph(
        "Interpretive note: Results must be interpreted by a qualified healthcare professional in the context of the individual's clinical history."
    )
    d.add_paragraph("End of synthetic test report.")
    d.add_paragraph("QA FIXTURE ONLY — ALL SUBJECT DETAILS AND RESULTS ARE FICTIONAL")

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("Hermeneus_Populated_Synthetic_Lab_Report.docx", _to_bytes(d), DOCX_MIME)},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["report_type"] == "mixed_report"
    assert body["parameter_count"] == 51
    assert body["complete_count"] == 47
    assert body["partial_count"] == 4
    assert body["ambiguous_count"] == 0
    assert body["failed_count"] == 0

    meta = body["metadata"]["fields"]
    assert meta == {
        "patient_name": "SYNTHETIC SUBJECT 001",
        "patient_id": "QA-SYN-2026-1208",
        "age_sex": "38 years / F (fictional)",
        "accession_number": "NSD-QA-1208-001",
        "specimen": "Serum and EDTA whole blood",
        "collection_date": "08-Dec-2026 08:15",
        "received_date": "08-Dec-2026 09:05",
        "report_date": "08-Dec-2026 12:40",
        "ordering_unit": "Synthetic QA Clinic",
        "fasting_status": "Yes — 10 hours",
    }

    by_name = {p["parameter"]: p for p in body["parameters"]}
    assert len(by_name) == 51
    assert (by_name["Pus Cells"]["value"], by_name["Pus Cells"]["unit"], by_name["Pus Cells"]["reference_range"]) == ("2–4", "/HPF", "0–5")
    assert (by_name["RBC"]["value"], by_name["RBC"]["unit"], by_name["RBC"]["reference_range"]) == ("0–1", "/HPF", "0–2")
    assert (by_name["Epithelial Cells"]["value"], by_name["Epithelial Cells"]["unit"], by_name["Epithelial Cells"]["reference_range"]) == ("Few", "/HPF", None)
    assert (by_name["Casts"]["value"], by_name["Casts"]["unit"], by_name["Casts"]["reference_range"]) == ("Not Seen", None, "Not Seen")
    assert (by_name["Crystals"]["value"], by_name["Crystals"]["unit"], by_name["Crystals"]["reference_range"]) == ("Nil", None, "Nil")
    assert (by_name["Bacteria"]["value"], by_name["Bacteria"]["unit"], by_name["Bacteria"]["reference_range"]) == ("Not Detected", None, "Not Detected")
    assert (by_name["Glycated haemoglobin (HbA1c)"]["value"], by_name["Glycated haemoglobin (HbA1c)"]["unit"], by_name["Glycated haemoglobin (HbA1c)"]["reference_range"]) == ("5.4", "%", "4.0–5.6 %")
    assert (by_name["estimated average glucose (eAG)"]["value"], by_name["estimated average glucose (eAG)"]["unit"], by_name["estimated average glucose (eAG)"]["reference_range"]) == ("108", "mg/dL", None)
    assert (by_name["Vitamin B12"]["value"], by_name["Vitamin B12"]["unit"], by_name["Vitamin B12"]["reference_range"]) == ("420", "pg/mL", "200–900 pg/mL")
    assert (by_name["25-OH Vitamin D"]["value"], by_name["25-OH Vitamin D"]["unit"], by_name["25-OH Vitamin D"]["reference_range"]) == ("32", "ng/mL", "30–100 ng/mL")
    assert (by_name["Serum ferritin"]["value"], by_name["Serum ferritin"]["unit"], by_name["Serum ferritin"]["reference_range"]) == ("68", "ng/mL", "15–150 ng/mL")
    assert (by_name["C-reactive protein (CRP)"]["value"], by_name["C-reactive protein (CRP)"]["unit"], by_name["C-reactive protein (CRP)"]["reference_range"]) == ("2.1", "mg/L", "less than 5 mg/L")

    nfs = body["narrative_findings"]
    assert any(nf["label"] == "Sample integrity" and nf["text"] == "Acceptable" and nf["status"] == "reported" for nf in nfs)
    assert any(nf["label"] == "Clinical Finding" and nf["text"] == "No visible haemolysis reported." and nf["status"] == "reported" for nf in nfs)
    assert any(nf["label"] == "Repeat sample required" and nf["text"] == "No" and nf["status"] == "reported" for nf in nfs)
    assert not any(
        nf["status"] == "reported"
        and any(w in (nf["text"] or "").lower() for w in ("interpretive note", "fictional", "qa fixture"))
        for nf in nfs
    )
