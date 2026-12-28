"""Comprehensive tests for Health Timeline & Longitudinal Report Comparison."""

import io
import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

from docx import Document
from fastapi.testclient import TestClient

from app.db.database import get_db_connection
from app.main import app
from app.schemas.report import (
    ParameterRecord,
    ReportExtractionResponse,
    ReportMetadata,
)
from app.services.ai_providers import OpenAICompatibleProvider

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _register_and_login(client: TestClient, email: str, name: str = "Test Patient") -> str:
    resp = client.post(
        "/api/auth/register",
        json={"full_name": name, "email": email, "password": "Password123!"},
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def _insert_synthetic_report(
    *,
    user_id: str,
    report_id: str,
    filename: str,
    metadata_fields: dict[str, str],
    parameters: list[ParameterRecord],
    created_at: str = "2026-04-01T10:00:00+00:00",
) -> str:
    result_obj = ReportExtractionResponse(
        success=True,
        filename=filename,
        report_type="laboratory_parameters",
        extracted_text="Synthetic report content.",
        metadata=ReportMetadata(fields=metadata_fields, raw_entries=[]),
        parameters=parameters,
        parameter_count=len(parameters),
        complete_count=sum(1 for p in parameters if p.extraction_status == "complete"),
        partial_count=sum(1 for p in parameters if p.extraction_status == "partial"),
        ambiguous_count=sum(1 for p in parameters if p.extraction_status == "ambiguous"),
        failed_count=sum(1 for p in parameters if p.extraction_status == "failed"),
    )
    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO reports (
                id, user_id, filename, content_sha256, file_size_bytes,
                storage_rel_path, processing_status, report_type,
                parameter_count, complete_count, partial_count, ambiguous_count, failed_count,
                metadata_json, result_json, error_message, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'completed', 'laboratory_parameters', ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?)
            """,
            (
                report_id,
                user_id,
                filename,
                f"sha_{report_id}",
                1024,
                f"{user_id}/{report_id}.docx",
                result_obj.parameter_count,
                result_obj.complete_count,
                result_obj.partial_count,
                result_obj.ambiguous_count,
                result_obj.failed_count,
                json.dumps(metadata_fields),
                result_obj.model_dump_json(),
                created_at,
                created_at,
            ),
        )
        conn.commit()
    return report_id


def _param(
    name: str,
    value: str | None,
    unit: str | None,
    ref_range: str | None = None,
    *,
    flag: str | None = None,
    remarks: str | None = None,
    status: str = "complete",
    normalized: str | None = None,
) -> ParameterRecord:
    return ParameterRecord(
        parameter=name,
        normalized_parameter=normalized,
        value=value,
        unit=unit,
        reference_range=ref_range,
        result_flag=flag,
        remarks=remarks,
        extraction_status=status,  # type: ignore[arg-type]
    )


def test_timeline_requires_authentication_and_prevents_idor():
    anon = TestClient(app)
    assert anon.get("/api/reports/timeline/reports").status_code == 401
    assert anon.post("/api/reports/timeline/compare", json={"report_ids": ["r1", "r2"]}).status_code == 401
    assert anon.post("/api/reports/timeline/explain", json={"report_ids": ["r1", "r2"]}).status_code == 401

    client_a = TestClient(app)
    client_b = TestClient(app)
    user_a = _register_and_login(client_a, "alice.timeline@example.com", "Alice")
    _register_and_login(client_b, "bob.timeline@example.com", "Bob")

    _insert_synthetic_report(
        user_id=user_a,
        report_id="rep-a-1",
        filename="alice_jan.docx",
        metadata_fields={"collection_date": "2026-01-10"},
        parameters=[_param("Hemoglobin", "10.2", "g/dL", "12.0 - 15.5", flag="L")],
    )
    _insert_synthetic_report(
        user_id=user_a,
        report_id="rep-a-2",
        filename="alice_mar.docx",
        metadata_fields={"collection_date": "2026-03-10"},
        parameters=[_param("Hemoglobin", "11.5", "g/dL", "12.0 - 15.5", flag="L")],
    )

    # Bob must not see Alice's reports or compare/explain them
    bob_list = client_b.get("/api/reports/timeline/reports")
    assert bob_list.status_code == 200
    assert bob_list.json()["total"] == 0

    bob_cmp = client_b.post(
        "/api/reports/timeline/compare",
        json={"report_ids": ["rep-a-1", "rep-a-2"], "language": "en"},
    )
    assert bob_cmp.status_code == 404

    bob_exp = client_b.post(
        "/api/reports/timeline/explain",
        json={"report_ids": ["rep-a-1", "rep-a-2"], "language": "en"},
    )
    assert bob_exp.status_code == 404


def test_two_and_multiple_reports_chronological_matching_and_percentage_math():
    client = TestClient(app)
    uid = _register_and_login(client, "multi.timeline@example.com")

    # Uploaded OUT OF chronological order intentionally to verify lab date sorting
    _insert_synthetic_report(
        user_id=uid,
        report_id="rep-mar",
        filename="march_panel.docx",
        metadata_fields={"collection_date": "15 Mar 2026", "specimen": "Blood"},
        parameters=[
            _param("Hb", "11.5", "gm/dL", "12.0 - 15.5", flag="L", normalized="Hemoglobin"),
            _param("Fasting Blood Glucose", "112", "mg/dL", "70 - 99", flag="H"),
            _param("Platelet Count", "225", "10^9/L", "150 - 450"),
            _param("Ketones", "0", "mg/dL", "0 - 5"),
        ],
        created_at="2026-03-16T09:00:00+00:00",
    )
    _insert_synthetic_report(
        user_id=uid,
        report_id="rep-jan",
        filename="january_panel.docx",
        metadata_fields={"collection_date": "2026-01-05", "specimen": "Whole Blood"},
        parameters=[
            _param("Hemoglobin", "10.2", "g/dL", "12.0 - 15.5", flag="L"),
            _param("Fasting Glucose", "125", "mg%", "70 - 99", flag="H", normalized="Fasting Blood Glucose"),
            _param("Platelet Count", "220", "x10^3/uL", "150 - 450"),
            _param("Ketones", "0", "mg/dL", "0 - 5"),
            _param("Vitamin D", "28", "ng/mL", "30 - 100", flag="L"),
        ],
        created_at="2026-04-01T12:00:00+00:00",
    )
    # 3rd intermediate report missing Fasting Glucose & Ketones cleanly
    _insert_synthetic_report(
        user_id=uid,
        report_id="rep-feb",
        filename="february_cbc.docx",
        metadata_fields={"report_date": "02 Feb 2026"},
        parameters=[
            _param("Haemoglobin", "10.8", "g/dL", "12.0 - 15.5", flag="L"),
            _param("Platelet Count", "220", "k/uL", "150 - 450"),
        ],
        created_at="2026-02-03T10:00:00+00:00",
    )

    list_resp = client.get("/api/reports/timeline/reports")
    assert list_resp.status_code == 200
    listed = list_resp.json()
    assert listed["total"] == 3
    assert listed["verified_date_count"] == 3
    assert [r["report_id"] for r in listed["reports"]] == ["rep-jan", "rep-feb", "rep-mar"]

    # Validation: < 2 reports rejected
    assert client.post("/api/reports/timeline/compare", json={"report_ids": ["rep-jan"]}).status_code == 422

    # 2-report comparison (zero denominator check via 0 -> +5 or Ketones 0 -> 0)
    resp_two = client.post(
        "/api/reports/timeline/compare",
        json={"report_ids": ["rep-mar", "rep-jan"], "language": "en"},
    )
    assert resp_two.status_code == 200
    data_two = resp_two.json()
    assert data_two["summary"]["comparable_count"] == 4
    assert data_two["summary"]["not_comparable_count"] == 1  # Vitamin D in only 1 report

    by_key = {item["canonical_key"]: item for item in data_two["comparable_parameters"]}
    hb = by_key["hemoglobin"]
    assert hb["previous_numeric"] == 10.2
    assert hb["latest_numeric"] == 11.5
    assert hb["absolute_change_display"] == "+1.3"
    assert hb["percent_change_display"] == "+12.7%"
    assert hb["direction"] == "increased"
    assert hb["reference_intervals_compatible"] is True
    assert hb["verified_reference_band"]["lower"] == 12.0
    assert hb["verified_reference_band"]["upper"] == 15.5
    # Verify medically neutral language (never claims "improvement")
    assert "improv" not in hb["change_summary"].lower()

    gluc = by_key["fasting blood glucose"]
    assert gluc["direction"] == "decreased"
    assert gluc["absolute_change_display"] == "-13"
    assert gluc["percent_change_display"] == "-10.4%"

    plt = by_key["platelet count"]
    assert plt["absolute_change_display"] == "+5"
    assert plt["percent_change_display"] == "+2.3%"

    ket = by_key["ketones"]
    assert ket["direction"] == "unchanged"
    assert ket["percent_change"] is None
    assert ket["percent_change_unavailable_reason"] == "baseline_zero"

    non_comp = {item["canonical_key"]: item for item in data_two["not_comparable_parameters"]}
    assert non_comp["vitamin d (25-hydroxy)"]["reason_code"] == "single_observation_only"

    # 3-report comparison checks intermediate missing parameter tracking
    resp_three = client.post(
        "/api/reports/timeline/compare",
        json={"report_ids": ["rep-mar", "rep-jan", "rep-feb"], "language": "en"},
    )
    assert resp_three.status_code == 200
    data_three = resp_three.json()
    assert [r["report_id"] for r in data_three["reports"]] == ["rep-jan", "rep-feb", "rep-mar"]
    hb3 = next(c for c in data_three["comparable_parameters"] if c["canonical_key"] == "hemoglobin")
    assert [pt["numeric_value"] for pt in hb3["observations"]] == [10.2, 10.8, 11.5]
    assert hb3["has_missing_reports"] is False

    gluc3 = next(c for c in data_three["comparable_parameters"] if c["canonical_key"] == "fasting blood glucose")
    assert gluc3["has_missing_reports"] is True
    assert gluc3["observations"][1]["missing_in_report"] is True
    assert gluc3["observations"][1]["is_plottable"] is False


def test_matching_safety_rules_and_non_comparable_reasons():
    client = TestClient(app)
    uid = _register_and_login(client, "safety.timeline@example.com")

    _insert_synthetic_report(
        user_id=uid,
        report_id="rep-1",
        filename="lab_a.docx",
        metadata_fields={"collection_date": "2026-01-10"},
        parameters=[
            _param("Glucose", "100", "mg/dL", "70 - 99"),
            _param("Calcium", "9.2", None, "8.5 - 10.2"),  # Missing unit
            _param("Creatinine", "0.9", "mg/dL", "0.6 - 1.2", remarks="Specimen: Blood"),
            _param("TSH", "2.1", "mIU/L", "0.4 - 4.0", remarks="Method: CLIA"),
            _param("HIV Antibody", "Negative", None, "Negative"),
            _param("Ferritin", "<5", "ng/mL", "15 - 150"),
            _param("CRP", "Pending", "mg/L", "0 - 5"),
            _param("Iron", "80", "ug/dL", "60 - 170", status="ambiguous"),
            _param("Sodium", "138", "mEq/L", "135 - 145"),
            _param("Sodium", "140", "mEq/L", "135 - 145"),  # Duplicate inside same report
            _param("LDL Cholesterol", "110", "mg/dL", "< 100"),
            _param("ALT", "0", "U/L", "7 - 56"),
        ],
    )
    _insert_synthetic_report(
        user_id=uid,
        report_id="rep-2",
        filename="lab_b.docx",
        metadata_fields={"collection_date": "2026-02-20"},
        parameters=[
            _param("Glucose", "5.8", "mmol/L", "3.9 - 5.5"),  # Incompatible unit
            _param("Calcium", "9.4", "mg/dL", "8.5 - 10.2"),  # Missing unit in rep-1
            _param("Creatinine", "85", "mg/dL", "40 - 150", remarks="Specimen: Urine"),  # Specimen mismatch
            _param("TSH", "2.4", "mIU/L", "0.35 - 5.5", remarks="Method: ELISA"),  # Methodology mismatch
            _param("HIV Antibody", "Positive", None, "Negative"),  # Qualitative
            _param("Ferritin", "22", "ng/mL", "15 - 150"),  # Inequality in rep-1
            _param("CRP", "4.2", "mg/L", "0 - 5"),  # Only 1 valid value
            _param("Iron", "90", "ug/dL", "60 - 170"),  # Ambiguous extraction in rep-1
            _param("Sodium", "139", "mEq/L", "135 - 145"),
            _param("LDL Cholesterol", "95", "mg/dL", "< 130"),  # Different reference interval!
            _param("ALT", "25", "U/L", "7 - 56"),  # Zero denominator 0 -> 25
        ],
    )

    resp = client.post(
        "/api/reports/timeline/compare",
        json={"report_ids": ["rep-1", "rep-2"], "language": "en"},
    )
    assert resp.status_code == 200
    body = resp.json()

    non_comp = {item["canonical_key"]: item for item in body["not_comparable_parameters"]}
    assert non_comp["glucose"]["reason_code"] == "incompatible_units"
    assert non_comp["calcium"]["reason_code"] == "missing_unit"
    assert non_comp["creatinine"]["reason_code"] == "specimen_mismatch"
    assert non_comp["thyroid stimulating hormone (tsh)"]["reason_code"] == "methodology_mismatch"
    assert non_comp["hiv antibody"]["reason_code"] == "qualitative_result"
    assert non_comp["ferritin"]["reason_code"] == "invalid_numeric_value"
    assert non_comp["c-reactive protein (crp)"]["reason_code"] == "missing_value"
    assert non_comp["iron"]["reason_code"] == "ambiguous_extraction"
    assert non_comp["sodium"]["reason_code"] == "duplicate_within_report"

    comp = {item["canonical_key"]: item for item in body["comparable_parameters"]}
    # Different reference intervals keep both intervals visible without a misleading merged band
    ldl = comp["ldl cholesterol"]
    assert ldl["reference_intervals_compatible"] is False
    assert ldl["verified_reference_band"] is None
    assert ldl["previous_reference_range"] == "< 100"
    assert ldl["latest_reference_range"] == "< 130"
    assert "reference intervals differed" in ldl["change_summary"].lower()

    # Zero denominator handled safely
    alt = comp["alanine aminotransferase (alt / sgpt)"]
    assert alt["absolute_change_display"] == "+25"
    assert alt["percent_change"] is None
    assert alt["percent_change_unavailable_reason"] == "baseline_zero"


def test_missing_and_ambiguous_report_dates_never_substitute_upload_date():
    client = TestClient(app)
    uid = _register_and_login(client, "dates.timeline@example.com")

    _insert_synthetic_report(
        user_id=uid,
        report_id="rep-ambig",
        filename="ambig_date.docx",
        metadata_fields={"collection_date": "04/05/2026"},
        parameters=[_param("Hemoglobin", "12.0", "g/dL", "12.0 - 15.5")],
        created_at="2026-06-01T10:00:00+00:00",
    )
    _insert_synthetic_report(
        user_id=uid,
        report_id="rep-missing",
        filename="no_date.docx",
        metadata_fields={},
        parameters=[_param("Hemoglobin", "13.1", "g/dL", "12.0 - 15.5")],
        created_at="2026-06-15T10:00:00+00:00",
    )

    listed = client.get("/api/reports/timeline/reports").json()
    by_id = {r["report_id"]: r for r in listed["reports"]}
    assert by_id["rep-ambig"]["date_status"] == "ambiguous"
    assert by_id["rep-ambig"]["report_date_iso"] is None
    assert by_id["rep-missing"]["date_status"] == "missing"
    assert by_id["rep-missing"]["report_date_iso"] is None

    cmp_resp = client.post(
        "/api/reports/timeline/compare",
        json={"report_ids": ["rep-ambig", "rep-missing"], "language": "en"},
    )
    assert cmp_resp.status_code == 200
    data = cmp_resp.json()
    assert data["summary"]["comparable_count"] == 0
    assert data["not_comparable_parameters"][0]["reason_code"] == "missing_report_date"


def test_ai_explanation_validation_fallback_and_multilingual_hi_gu():
    client = TestClient(app)
    uid = _register_and_login(client, "ai.timeline@example.com")

    _insert_synthetic_report(
        user_id=uid,
        report_id="ai-1",
        filename="jan.docx",
        metadata_fields={"collection_date": "2026-01-10"},
        parameters=[_param("Hemoglobin", "10.2", "g/dL", "12.0 - 15.5", flag="L")],
    )
    _insert_synthetic_report(
        user_id=uid,
        report_id="ai-2",
        filename="mar.docx",
        metadata_fields={"collection_date": "2026-03-10"},
        parameters=[_param("Hemoglobin", "11.5", "g/dL", "12.0 - 15.5", flag="L")],
    )

    fake_provider = OpenAICompatibleProvider(
        name="groq",
        api_key="test-key",
        model="test-model",
        base_url="https://example.invalid/v1",
        enabled_flag=True,
    )

    # 1. AI attempts to hallucinate unverified number (99.9) -> rejected -> falls back deterministically
    with (
        patch("app.services.timeline_service.build_configured_providers", return_value=[fake_provider]),
        patch(
            "app.services.timeline_service._call_provider_for_timeline",
            new=AsyncMock(return_value=json.dumps({"summary": "Hemoglobin changed to 99.9 g/dL.", "highlights": ["Hb +1.3"]})),
        ),
    ):
        resp_hallucinated = client.post(
            "/api/reports/timeline/explain",
            json={"report_ids": ["ai-1", "ai-2"], "language": "en"},
        )
    assert resp_hallucinated.status_code == 200, resp_hallucinated.text
    body1 = resp_hallucinated.json()
    assert body1["is_deterministic_fallback"] is True
    assert body1["provider_used"] == "local_deterministic"
    assert "99.9" not in body1["summary"]

    # 2. AI uses unsafe clinical improvement phrasing -> rejected -> deterministic fallback
    with (
        patch("app.services.timeline_service.build_configured_providers", return_value=[fake_provider]),
        patch(
            "app.services.timeline_service._call_provider_for_timeline",
            new=AsyncMock(return_value=json.dumps({"summary": "Your anemia has improved nicely.", "highlights": ["Hb improved to 11.5"]})),
        ),
    ):
        resp_unsafe = client.post(
            "/api/reports/timeline/explain",
            json={"report_ids": ["ai-1", "ai-2"], "language": "en"},
        )
    assert resp_unsafe.status_code == 200
    assert resp_unsafe.json()["is_deterministic_fallback"] is True

    # 3. Valid grounded AI response passes verification
    with (
        patch("app.services.timeline_service.build_configured_providers", return_value=[fake_provider]),
        patch(
            "app.services.timeline_service._call_provider_for_timeline",
            new=AsyncMock(
                return_value=json.dumps(
                    {
                        "summary": "Between 10 Jan 2026 and 10 Mar 2026, Hemoglobin increased from 10.2 g/dL to 11.5 g/dL.",
                        "highlights": ["Hemoglobin changed by +1.3 g/dL (+12.7%)."],
                    }
                )
            ),
        ),
    ):
        resp_valid = client.post(
            "/api/reports/timeline/explain",
            json={"report_ids": ["ai-1", "ai-2"], "language": "en"},
        )
    assert resp_valid.status_code == 200
    valid_body = resp_valid.json()
    assert valid_body["is_deterministic_fallback"] is False
    assert valid_body["provider_used"] == "groq"

    # 4. Hindi & Gujarati deterministic comparison + explanation fallback produce non-empty Devanagari / Gujarati text
    for lang, char_check in [("hi", lambda s: any("\u0900" <= c <= "\u097f" for c in s)), ("gu", lambda s: any("\u0a80" <= c <= "\u0aff" for c in s))]:
        with patch("app.services.timeline_service.build_configured_providers", return_value=[]):
            cmp_loc = client.post(
                "/api/reports/timeline/compare",
                json={"report_ids": ["ai-1", "ai-2"], "language": lang},
            )
            exp_loc = client.post(
                "/api/reports/timeline/explain",
                json={"report_ids": ["ai-1", "ai-2"], "language": lang},
            )
        assert cmp_loc.status_code == 200
        assert exp_loc.status_code == 200
        assert char_check(cmp_loc.json()["deterministic_overview"])
        assert char_check(cmp_loc.json()["comparable_parameters"][0]["change_summary"])
        assert char_check(exp_loc.json()["summary"])


def test_safe_equivalent_reference_interval_normalization_and_safety_guards():
    client = TestClient(app)
    uid = _register_and_login(client, "refrange.timeline@example.com")

    _insert_synthetic_report(
        user_id=uid,
        report_id="ref-1",
        filename="lipid_a.docx",
        metadata_fields={"collection_date": "2026-01-12", "specimen": "Serum"},
        parameters=[
            _param("Total Cholesterol", "190", "mg/dL", "Desirable: <200"),
            _param("Triglycerides", "145", "mg/dL", "Desirable: <150 | Borderline: 150-199"),
            _param("HDL Cholesterol", "48", "mg/dL", ">=40"),
        ],
    )
    _insert_synthetic_report(
        user_id=uid,
        report_id="ref-2",
        filename="lipid_b.docx",
        metadata_fields={"collection_date": "2026-03-12", "specimen": "Serum"},
        parameters=[
            _param("Total Cholesterol", "182", "mg/dL", "<200"),
            _param("Triglycerides", "140", "mg/dL", "<150"),
            _param("HDL Cholesterol", "52", "mg/dL", ">40"),
        ],
    )

    resp = client.post(
        "/api/reports/timeline/compare",
        json={"report_ids": ["ref-1", "ref-2"], "language": "en"},
    )
    assert resp.status_code == 200
    by_key = {item["canonical_key"]: item for item in resp.json()["comparable_parameters"]}

    # Benign prefix 'Desirable: <200' == '<200' while preserving original printed source text
    tc = by_key["total cholesterol"]
    assert tc["reference_intervals_compatible"] is True
    assert tc["verified_reference_band"]["kind"] == "upper_bound"
    assert tc["verified_reference_band"]["upper"] == 200.0
    assert tc["previous_reference_range"] == "Desirable: <200"
    assert tc["latest_reference_range"] == "<200"

    # Multi-tier stratified interval stays marked incompatible against single-tier '<150'
    tg = by_key["triglycerides"]
    assert tg["reference_intervals_compatible"] is False
    assert tg["verified_reference_band"] is None

    # Strict '>' vs inclusive '>=' stays incompatible
    hdl = by_key["hdl cholesterol"]
    assert hdl["reference_intervals_compatible"] is False
    assert hdl["verified_reference_band"] is None
