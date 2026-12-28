"""Regression suite for document-section classification, narrative findings, susceptibility panels, and continuation tables."""

import io
from pathlib import Path
from docx import Document

from tests.conftest import make_authenticated_client

client = make_authenticated_client("culture_sections")
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _to_bytes(doc: Document) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_real_urine_culture_sensitivity_fixture():
    fixture_path = Path(__file__).resolve().parent / "fixtures" / "urine-culture-sensitivity.docx"
    assert fixture_path.exists()

    resp = client.post(
        "/api/reports/upload",
        files={"file": ("urine-culture-sensitivity.docx", fixture_path.read_bytes(), DOCX_MIME)},
    )
    assert resp.status_code == 200
    body = resp.json()

    # Must classify as microbiology culture & sensitivity and NOT turn headers/serial numbers into 40 lab params
    assert body["report_type"] == "microbiology_culture_sensitivity"
    assert body["parameter_count"] == 0
    assert body["ambiguous_count"] == 0

    # Narrative microbiology findings extracted cleanly with template/boilerplate vs blank distinction
    nf_labels = [nf["label"] for nf in body["narrative_findings"]]
    assert "Section / Study Heading" in nf_labels
    assert "Sample Type" in nf_labels
    assert "Organism Isolated" in nf_labels
    assert "Colony Count" in nf_labels
    assert any(
        nf["text"] == "Culture and Sensitivity" and nf["status"] == "template_heading"
        for nf in body["narrative_findings"]
    )
    assert any(
        nf["text"] == "Sterile after 48 Hours. Incubation at 37°C."
        and nf["status"] == "uncertain_boilerplate"
        and nf["evidence_note"] is not None
        for nf in body["narrative_findings"]
    )
    assert any(
        nf["label"] == "Colony Count" and nf["status"] == "template_placeholder"
        for nf in body["narrative_findings"]
    )
    assert all(nf["status"] != "reported" for nf in body["narrative_findings"])

    # Antibiotic susceptibility panel extracted cleanly with 39 entries and all blank sensitivities preserved as None
    assert len(body["antibiotic_sensitivity_panels"]) == 1
    panel = body["antibiotic_sensitivity_panels"][0]
    assert panel["total_count"] == 39
    assert panel["reported_count"] == 0
    assert panel["missing_count"] == 39
    assert panel["entries"][0]["serial_number"] == "1"
    assert panel["entries"][0]["antibiotic"] == "AMOXYCLAV (AMC)"
    assert panel["entries"][0]["sensitivity"] is None
    assert panel["entries"][-1]["serial_number"] == "39"
    assert panel["entries"][-1]["antibiotic"] == "VANCOMYCIN (VA)"
    assert panel["entries"][-1]["sensitivity"] is None
    assert all(e["extraction_status"] == "partial" for e in panel["entries"])


def test_paragraph_only_and_narrative_with_metadata_reports():
    # Paragraph-only lab parameters
    d1 = Document()
    d1.add_paragraph("Report ID: P-101 | Patient Name: Para Subject")
    d1.add_paragraph("Hemoglobin: 13.8 g/dL (12.0 - 16.0)")
    d1.add_paragraph("Fasting Glucose: 91 mg/dL (70 - 99)")
    r1 = client.post("/api/reports/upload", files={"file": ("para_only.docx", _to_bytes(d1), DOCX_MIME)}).json()
    assert r1["report_type"] == "laboratory_parameters"
    assert r1["parameter_count"] == 2
    assert r1["complete_count"] == 2

    # Narrative clinical report with metadata
    d2 = Document()
    d2.add_paragraph("Patient Name: Narrative Case | Collection Date: 2026-12-08 | Sample Type: Sputum")
    d2.add_paragraph("No pathogenic aerobic bacterial growth isolated after 48 hours of aerobic incubation.")
    r2 = client.post("/api/reports/upload", files={"file": ("narrative_meta.docx", _to_bytes(d2), DOCX_MIME)}).json()
    assert r2["parameter_count"] == 0
    assert len(r2["narrative_findings"]) >= 1
    assert any("No pathogenic aerobic bacterial growth" in (nf["text"] or "") for nf in r2["narrative_findings"])
    assert r2["metadata"]["fields"]["patient_name"] == "Narrative Case"
    assert r2["metadata"]["fields"]["specimen"] == "Sputum"


def test_susceptibility_table_with_reported_values_and_continuation_across_pages():
    d = Document()
    d.add_paragraph("MICROBIOLOGY")
    d.add_paragraph("Sample Type: Midstream Urine")
    d.add_paragraph("Organism Isolated: Escherichia coli")

    # Page 1 table with headers
    t1 = d.add_table(rows=3, cols=3)
    for c_i, h in enumerate(["S. No.", "Antibiotic", "Sensitivity"]):
        t1.cell(0, c_i).text = h
    for c_i, v in enumerate(["1", "AMIKACIN (AK)", "Sensitive"]):
        t1.cell(1, c_i).text = v
    for c_i, v in enumerate(["2", "AMPICILLIN (AMP)", "Resistant"]):
        t1.cell(2, c_i).text = v

    d.add_page_break()

    # Page 2 continuation table WITHOUT repeated headers
    t2 = d.add_table(rows=2, cols=3)
    for c_i, v in enumerate(["3", "NITROFURANTOIN (NIT)", "Sensitive"]):
        t2.cell(0, c_i).text = v
    for c_i, v in enumerate(["4", "CIPROFLOXACIN (CIP)", ""]):
        t2.cell(1, c_i).text = v

    resp = client.post("/api/reports/upload", files={"file": ("split_sensitivity.docx", _to_bytes(d), DOCX_MIME)})
    assert resp.status_code == 200
    body = resp.json()
    assert body["report_type"] == "microbiology_culture_sensitivity"
    assert body["parameter_count"] == 0
    assert len(body["antibiotic_sensitivity_panels"]) == 1
    panel = body["antibiotic_sensitivity_panels"][0]
    assert panel["organism"] == "Escherichia coli"
    assert panel["sample_type"] == "Midstream Urine"
    assert panel["total_count"] == 4
    assert panel["reported_count"] == 3
    assert panel["missing_count"] == 1
    assert [e["antibiotic"] for e in panel["entries"]] == [
        "AMIKACIN (AK)",
        "AMPICILLIN (AMP)",
        "NITROFURANTOIN (NIT)",
        "CIPROFLOXACIN (CIP)",
    ]
    assert [e["sensitivity"] for e in panel["entries"]] == ["Sensitive", "Resistant", "Sensitive", None]


def test_ordinary_lab_continuation_table_without_repeated_headers_and_mixed_report():
    d = Document()
    # Ordinary lab table continued on page 2 without repeating headers
    t1 = d.add_table(rows=2, cols=4)
    for c_i, h in enumerate(["Parameter", "Result", "Unit", "Reference Range"]):
        t1.cell(0, c_i).text = h
    for c_i, v in enumerate(["ALT", "42", "U/L", "7 - 45"]):
        t1.cell(1, c_i).text = v

    d.add_page_break()

    t2 = d.add_table(rows=2, cols=4)
    for c_i, v in enumerate(["AST", "31", "U/L", "8 - 40"]):
        t2.cell(0, c_i).text = v
    for c_i, v in enumerate(["ALP", "95", "U/L", "44 - 147"]):
        t2.cell(1, c_i).text = v

    d.add_paragraph("Clinical urine microscopy remained sterile after 48 hours of incubation.")

    resp = client.post("/api/reports/upload", files={"file": ("mixed_continuation.docx", _to_bytes(d), DOCX_MIME)})
    assert resp.status_code == 200
    body = resp.json()
    assert body["report_type"] == "mixed_report"
    assert body["parameter_count"] == 3
    assert body["complete_count"] == 3
    assert [(p["parameter"], p["value"], p["unit"], p["reference_range"]) for p in body["parameters"]] == [
        ("ALT", "42", "U/L", "7 - 45"),
        ("AST", "31", "U/L", "8 - 40"),
        ("ALP", "95", "U/L", "44 - 147"),
    ]
    assert any("sterile after 48 hours" in (nf["text"] or "") for nf in body["narrative_findings"])


def test_standalone_headerless_serial_table_never_uses_serials_as_values():
    d = Document()
    t = d.add_table(rows=4, cols=3)
    for r_i, (s, n, r) in enumerate([
        ("1", "Serum Sodium", "140"),
        ("2", "Serum Potassium", "4.2"),
        ("3", "Serum Chloride", "102"),
        ("4", "Serum Bicarbonate", "24"),
    ]):
        t.cell(r_i, 0).text = s
        t.cell(r_i, 1).text = n
        t.cell(r_i, 2).text = r

    resp = client.post("/api/reports/upload", files={"file": ("serial_headerless.docx", _to_bytes(d), DOCX_MIME)})
    assert resp.status_code == 200
    body = resp.json()
    assert body["parameter_count"] == 4
    assert [(p["parameter"], p["value"]) for p in body["parameters"]] == [
        ("Serum Sodium", "140"),
        ("Serum Potassium", "4.2"),
        ("Serum Chloride", "102"),
        ("Serum Bicarbonate", "24"),
    ]


def test_confirmed_culture_findings_vs_template_boilerplate_and_instructions():
    # A. Populated report with patient/specimen/organism evidence + instruction line
    d_pop = Document()
    d_pop.add_paragraph("MICROBIOLOGY")
    d_pop.add_paragraph("Patient Name: Case Verified | Date of Sample Collection: 2026-12-08")
    d_pop.add_paragraph("Sample Type: Midstream Urine")
    d_pop.add_paragraph("Organism Isolated: Klebsiella pneumoniae")
    d_pop.add_paragraph("Colony Count: >100,000 CFU/mL")
    d_pop.add_paragraph("Heavy growth of mucoid lactose fermenting colonies observed at 24 hours.")
    d_pop.add_paragraph("Please correlate clinically with antimicrobial therapy.")

    r_pop = client.post(
        "/api/reports/upload",
        files={"file": ("populated_culture.docx", _to_bytes(d_pop), DOCX_MIME)},
    ).json()
    statuses = {nf["text"]: nf["status"] for nf in r_pop["narrative_findings"]}
    assert statuses["Midstream Urine"] == "reported"
    assert statuses["Klebsiella pneumoniae"] == "reported"
    assert statuses["Heavy growth of mucoid lactose fermenting colonies observed at 24 hours."] == "reported"
    assert statuses["Please correlate clinically with antimicrobial therapy."] == "uncertain_boilerplate"

    # B. Partial form where patient name exists, but specimen/organism/colony slots are blank/placeholders
    d_blank = Document()
    d_blank.add_paragraph("MICROBIOLOGY")
    d_blank.add_paragraph("Culture and Sensitivity")
    d_blank.add_paragraph("Patient Name: Blank Form Case")
    d_blank.add_paragraph("Sterile after 48 Hours. Incubation at 37°C.")
    d_blank.add_paragraph("Sample Type: ")
    d_blank.add_paragraph("Organism Isolated: ")
    d_blank.add_paragraph("Colony Count: <______> Cfu/ml.")

    r_blank = client.post(
        "/api/reports/upload",
        files={"file": ("unpopulated_form.docx", _to_bytes(d_blank), DOCX_MIME)},
    ).json()
    by_text = {nf["text"]: nf for nf in r_blank["narrative_findings"]}
    assert by_text["Culture and Sensitivity"]["status"] == "template_heading"
    assert by_text["Sterile after 48 Hours. Incubation at 37°C."]["status"] == "uncertain_boilerplate"
    assert by_text["<______> Cfu/ml."]["status"] == "template_placeholder"
    assert by_text[None]["status"] == "missing_value"

