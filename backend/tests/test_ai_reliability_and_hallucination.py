"""Exhaustive reliability, anti-hallucination, concurrency, cache-invalidation, and clinical edge-case tests for Hermeneus AI explanations."""

import asyncio
import io
import json
from docx import Document
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.db.database import get_db_connection
from app.main import app
from app.services.ai_providers import (
    BaseAIProvider,
    LocalDeterministicProvider,
    ProviderCallError,
    TELEMETRY_REGISTRY,
    build_configured_providers,
)
from app.services.ai_validator import parse_explanation_json
from app.services.explanation_service import generate_report_explanation

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _doc_bytes(builder_fn) -> bytes:
    d = Document()
    builder_fn(d)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def _comprehensive_edge_report(d: Document) -> None:
    d.add_paragraph("COMPREHENSIVE EDGE CASE LAB REPORT")
    t1 = d.add_table(rows=10, cols=5)
    rows = [
        ["Parameter", "Result", "Unit", "Reference Interval", "Flag"],
        ["Hemoglobin", "13.5", "g/dL", "12.0 - 16.0", ""],
        ["Sodium", "131", "mmol/L", "135 - 145", "L"],
        ["AST", "64", "U/L", "10 - 40", "H"],
        ["Estimated GFR", "74", "mL/min/1.73m2", "", ""],
        ["Vitamin Status Score", "22", "", "15 - 50", ""],
        ["Blasts Count", "0", "%", "0 - 1", ""],
        ["Delta Osmolality", "-1.5", "mOsm/kg", "-10 - 10", ""],
        ["HIV Screen", "Reactive", "", "Non-reactive", ""],
        ["Pending Analyte", "", "mg/dL", "10 - 20", ""],
    ]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            t1.cell(r_i, c_i).text = val

    # Duplicate parameter + conflicting duplicate value in narrative
    d.add_paragraph("Duplicate check: Hemoglobin 13.5 g/dL (reference 12.0 - 16.0 g/dL).")
    d.add_paragraph("Conflicting note: AST: 79 U/L.")

    # Microbiology section with MIC + S/I/R
    d.add_paragraph("URINE CULTURE & SUSCEPTIBILITY")
    d.add_paragraph("Organism isolated: Klebsiella pneumoniae.")
    t_ab = d.add_table(rows=4, cols=5)
    for r_i, row in enumerate([
        ["S. No.", "Antibiotic", "MIC", "Interpretation", "Method"],
        ["1", "Amikacin", "<=2", "S", "Microdilution"],
        ["2", "Ciprofloxacin", "1", "I", "Microdilution"],
        ["3", "Ampicillin", ">=32", "R", "Microdilution"],
    ]):
        for c_i, val in enumerate(row):
            t_ab.cell(r_i, c_i).text = val


def _blank_report(d: Document) -> None:
    d.add_paragraph("EMPTY HOSPITAL TEMPLATE")
    d.add_paragraph("Specimen: Urine")


def _headerless_unusual_table_report(d: Document) -> None:
    d.add_paragraph("BIOCHEMISTRY PANEL")
    tbl = d.add_table(rows=3, cols=3)
    rows = [
        ["Creatinine", "1.1 mg/dL", "0.6 - 1.2 mg/dL"],
        ["Urea", "32 mg/dL", "15 - 40"],
        ["Albumin", "4.1", ""],
    ]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            tbl.cell(r_i, c_i).text = val


class _TrackedProvider(BaseAIProvider):
    def __init__(self, name: str, model: str, handler, *, configured=True, enabled=True):
        self.name = name
        self.model = model
        self._handler = handler
        self._configured = configured
        self._enabled = enabled
        self.calls = 0

    @property
    def configured(self) -> bool:
        return self._configured

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def generate_explanation(self, report, target_parameters):
        self.calls += 1
        return await self._handler(report, target_parameters)


def _setup_user_with_report(email: str, doc_builder, filename: str):
    client = TestClient(app)
    reg = client.post(
        "/api/auth/register",
        json={"full_name": "Rel Tester", "email": email, "password": "RelPassword123!"},
    )
    assert reg.status_code == 201
    up = client.post(
        "/api/reports/upload",
        files={"file": (filename, _doc_bytes(doc_builder), DOCX_MIME)},
    )
    assert up.status_code == 200
    return client, reg.json(), up.json()


def test_deterministic_fallback_across_edge_microbiology_empty_and_headerless_reports():
    TELEMETRY_REGISTRY.reset()
    client, _u, edge_report = _setup_user_with_report(
        "edge.cases@example.com", _comprehensive_edge_report, "edge_comprehensive.docx"
    )
    rid = edge_report["report_id"]

    resp = client.post(f"/api/reports/{rid}/explain", json={})
    assert resp.status_code == 200
    data = resp.json()
    assert data["provider_used"] == "local_deterministic"
    by_name = {p["parameter"]: p for p in data["explanation"]["parameters"]}

    assert by_name["Hemoglobin"]["status"] == "within_range"
    assert by_name["Sodium"]["status"] == "below_range"
    assert by_name["AST"]["result"] == "64"
    assert by_name["Estimated GFR"]["status"] == "range_unavailable"
    assert by_name["Estimated GFR"]["reference_range"] is None
    assert by_name["Vitamin Status Score"]["unit"] is None
    assert by_name["Blasts Count"]["result"] == "0"
    assert by_name["Blasts Count"]["status"] == "within_range"
    assert by_name["Delta Osmolality"]["result"] == "-1.5"
    assert by_name["HIV Screen"]["result"] == "Reactive"
    assert by_name["Pending Analyte"]["result"] is None
    assert by_name["Pending Analyte"]["status"] == "missing_value"
    assert any("antibiotic susceptibility panel" in n.lower() for n in data["explanation"]["important_notes"])

    # Empty report with 0 structured parameters handles gracefully
    _, _, empty_rep = _setup_user_with_report("edge.empty@example.com", _blank_report, "empty_tmpl.docx")
    emp_resp = client.post(f"/api/reports/{empty_rep['report_id']}/explain", json={})
    # Cross-user check: client cannot access edge.empty's report!
    assert emp_resp.status_code == 404

    client2 = TestClient(app)
    client2.post(
        "/api/auth/login",
        json={"email": "edge.empty@example.com", "password": "RelPassword123!"},
    )
    emp_own = client2.post(f"/api/reports/{empty_rep['report_id']}/explain", json={})
    assert emp_own.status_code == 200
    assert emp_own.json()["explanation"]["parameters"] == []

    # Unusual headerless table formatting report
    c3, _, un_rep = _setup_user_with_report(
        "edge.headerless@example.com", _headerless_unusual_table_report, "headerless.docx"
    )
    un_own = c3.post(f"/api/reports/{un_rep['report_id']}/explain", json={})
    assert un_own.status_code == 200
    assert len(un_own.json()["explanation"]["parameters"]) == un_rep["parameter_count"]


def test_expanded_hallucination_rejections_zero_conversion_flags_units_and_diagnostics():
    _, user, rep = _setup_user_with_report(
        "hallucination.guard@example.com", _headerless_unusual_table_report, "guard.docx"
    )
    rid = rep["report_id"]
    params = rep["parameters"]

    # Find indices for Creatinine (complete), Albumin (no ref range, no unit)
    base_entries = [
        {
            "parameter": p["parameter"],
            "result": p["value"],
            "unit": p["unit"],
            "reference_range": p["reference_range"],
            "source_flag": p["result_flag"],
            "status": "range_unavailable" if p["reference_range"] is None else "within_range",
            "what_it_measures": "Measures routine analyte.",
            "simple_explanation": (
                f"Reported value is {p['value']} with no reference range provided."
                if p["reference_range"] is None
                else f"Reported value is {p['value']} against {p['reference_range']}."
            ),
            "limitations": [],
        }
        for p in params
    ]

    invalid_variants = [
        "",  # Empty response
        '{"summary": "Truncated JSON',  # Truncated JSON
        # Fabricated unit on unitless parameter
        [{**e, "unit": "g/dL"} if e["unit"] is None else e for e in base_entries],
        # Fabricated flag when source_flag is None
        [{**e, "source_flag": "H"} if idx == 0 else e for idx, e in enumerate(base_entries)],
        # Inferring "flagged" without source flag or range
        [
            {**e, "status": "flagged"} if e["reference_range"] is None else e
            for e in base_entries
        ],
        # Prescriptive treatment conclusion
        "PRESCRIPTION_VARIANT",
    ]

    for variant in invalid_variants:
        TELEMETRY_REGISTRY.reset()
        if variant == "PRESCRIPTION_VARIANT":
            raw_str = json.dumps(
                {
                    "summary": "This confirms kidney disease; treat with prescribed medication.",
                    "parameters": base_entries,
                    "important_notes": [],
                    "missing_information": [],
                    "disclaimer": "Educational only, not a diagnosis.",
                }
            )
        elif isinstance(variant, list):
            raw_str = json.dumps(
                {
                    "summary": "Summary of extracted panel.",
                    "parameters": variant,
                    "important_notes": [],
                    "missing_information": [],
                    "disclaimer": "Educational only, not a diagnosis.",
                }
            )
        else:
            raw_str = variant

        bad_p = _TrackedProvider(
            "gemini", "bad-model", lambda _r, _p, s=raw_str: asyncio.sleep(0, result=parse_explanation_json(s))
        )
        local = LocalDeterministicProvider()
        res = asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=rid,
                regenerate=True,
                providers_override=[bad_p, local],
            )
        )
        assert res.provider_used == "local_deterministic"
        assert res.fallback_occurred is True

    # Verify missing value converted to zero in prose is rejected when source value is None
    _, u2, comp_rep = _setup_user_with_report(
        "missing.zero@example.com", _comprehensive_edge_report, "zero_missing.docx"
    )
    pending = [p for p in comp_rep["parameters"] if p["parameter"] == "Pending Analyte"][0]
    TELEMETRY_REGISTRY.reset()
    sneaky_zero = json.dumps(
        {
            "summary": "Single missing item check.",
            "parameters": [
                {
                    "parameter": pending["parameter"],
                    "result": None,
                    "unit": pending["unit"],
                    "reference_range": pending["reference_range"],
                    "source_flag": None,
                    "status": "missing_value",
                    "what_it_measures": "Measures Pending Analyte.",
                    "simple_explanation": "Since blank, the value is 0 mg/dL.",
                    "limitations": [],
                }
            ],
            "important_notes": [],
            "missing_information": [],
            "disclaimer": "Educational only, not a diagnosis.",
        }
    )
    bad_zero = _TrackedProvider(
        "gemini",
        "bad-zero",
        lambda _r, _p: asyncio.sleep(0, result=parse_explanation_json(sneaky_zero)),
    )
    res_z = asyncio.run(
        generate_report_explanation(
            user_id=u2["id"],
            report_id=comp_rep["report_id"],
            parameter="Pending Analyte",
            regenerate=True,
            providers_override=[bad_zero, LocalDeterministicProvider()],
        )
    )
    assert res_z.provider_used == "local_deterministic"
    assert res_z.attempt_trail[0].outcome == "validation_rejected"


def test_sequential_waterfall_all_fail_error_preservation_concurrency_and_cache_invalidation():
    TELEMETRY_REGISTRY.reset()
    client, user, rep = _setup_user_with_report(
        "concurrency.cache@example.com", _headerless_unusual_table_report, "conc.docx"
    )
    rid = rep["report_id"]
    call_order = []

    async def fail_gemini(_r, _p):
        call_order.append("gemini")
        raise ProviderCallError("auth_error", "Suspended consumer key", retryable=False)

    async def fail_groq(_r, _p):
        call_order.append("groq")
        raise ProviderCallError("timeout", "Request timed out", retryable=False)

    p1 = _TrackedProvider("gemini", "g-1", fail_gemini)
    p2 = _TrackedProvider("groq", "q-1", fail_groq)
    p_unconf = _TrackedProvider("cerebras", "c-1", fail_groq, configured=False)

    # 1. If all providers fail (without local), original primary error is preserved in HTTP 503 detail
    try:
        asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=rid,
                providers_override=[p1, p2, p_unconf],
            )
        )
        raise AssertionError("Expected HTTPException 503")
    except HTTPException as exc:
        assert exc.status_code == 503
        assert isinstance(exc.detail, dict)
        assert exc.detail["primary_error_category"] == "auth_error"
        assert "suspended" in exc.detail["primary_error"].lower()
        assert [a["outcome"] for a in exc.detail["attempt_trail"]] == [
            "auth_error",
            "timeout",
            "skipped_unconfigured",
        ]
    # Strict sequential waterfall (never parallel calls, unconfigured skipped)
    assert call_order == ["gemini", "groq"]
    assert p_unconf.calls == 0

    # 2. Concurrent simultaneous requests trigger ONLY 1 provider call (in-flight lock + cache)
    TELEMETRY_REGISTRY.reset()
    base_entries = [
        {
            "parameter": p["parameter"],
            "result": p["value"],
            "unit": p["unit"],
            "reference_range": p["reference_range"],
            "source_flag": p["result_flag"],
            "status": "range_unavailable" if p["reference_range"] is None else "within_range",
            "what_it_measures": "Measures routine clinical analyte.",
            "simple_explanation": (
                f"Reported {p['value']} with no reference interval provided."
                if p["reference_range"] is None
                else f"Reported {p['value']} alongside range {p['reference_range']}."
            ),
            "limitations": [],
        }
        for p in rep["parameters"]
    ]
    valid_json_str = json.dumps(
        {
            "summary": "Concurrent safe explanation.",
            "parameters": base_entries,
            "important_notes": [],
            "missing_information": [],
            "disclaimer": "Educational explanation only, not a diagnosis.",
        }
    )

    async def slow_ok(_r, _p):
        await asyncio.sleep(0.05)
        return parse_explanation_json(valid_json_str)

    slow_provider = _TrackedProvider("gemini", "slow-ok", slow_ok)

    async def fire_three():
        return await asyncio.gather(
            generate_report_explanation(
                user_id=user["id"], report_id=rid, providers_override=[slow_provider]
            ),
            generate_report_explanation(
                user_id=user["id"], report_id=rid, providers_override=[slow_provider]
            ),
            generate_report_explanation(
                user_id=user["id"], report_id=rid, providers_override=[slow_provider]
            ),
        )

    r1, r2, r3 = asyncio.run(fire_three())
    assert slow_provider.calls == 1
    assert sum(1 for r in (r1, r2, r3) if r.cached) == 2

    # 3. Cache invalidation when underlying source extracted data changes!
    with get_db_connection() as conn:
        row = conn.execute("SELECT result_json FROM reports WHERE id = ?", (rid,)).fetchone()
        payload = json.loads(row["result_json"])
        payload["parameters"][0]["value"] = "2.4"  # Changed extracted value
        conn.execute(
            "UPDATE reports SET result_json = ? WHERE id = ?",
            (json.dumps(payload), rid),
        )

    reloaded = asyncio.run(
        generate_report_explanation(
            user_id=user["id"],
            report_id=rid,
            providers_override=[LocalDeterministicProvider()],
        )
    )
    assert reloaded.cached is False
    assert reloaded.provider_used == "local_deterministic"
    assert reloaded.explanation.parameters[0].result == "2.4"

    # 4. Priority sequence & telemetry summary validation
    ordered_names = [p.name for p in build_configured_providers()]
    assert ordered_names == [
        "sarvam",
        "gemini",
        "groq",
        "openrouter",
        "cerebras",
        "huggingface",
        "local_deterministic",
    ]
    status_json = client.get("/api/ai/providers/status").json()
    assert status_json["telemetry"]["total_requests"] >= 3
    assert status_json["telemetry"]["cache_hits"] >= 2
    assert status_json["telemetry"]["cache_hit_rate"] > 0


def test_multi_chunk_concurrent_merge_summary_counts_all_parameters_and_gemini_thinking_fallback(monkeypatch):
    from app.services import ai_providers
    from app.services.ai_providers import GeminiProvider

    TELEMETRY_REGISTRY.reset()
    # Build a 22-parameter synthetic report (> AI_MAX_PARAMETERS_PER_CALL=16 -> 2 chunks)
    def _build_22(d: Document) -> None:
        d.add_paragraph("MULTI CHUNK LAB PANEL")
        tbl = d.add_table(rows=23, cols=5)
        tbl.cell(0, 0).text = "Parameter"
        tbl.cell(0, 1).text = "Result"
        tbl.cell(0, 2).text = "Unit"
        tbl.cell(0, 3).text = "Reference Interval"
        tbl.cell(0, 4).text = "Flag"
        for i in range(1, 23):
            tbl.cell(i, 0).text = f"Analyte {i:02d}"
            tbl.cell(i, 1).text = "" if i == 21 else str(10 + i)
            tbl.cell(i, 2).text = "mg/dL"
            tbl.cell(i, 3).text = "" if i == 22 else "5 - 50"
            tbl.cell(i, 4).text = ""

    client, user, rep = _setup_user_with_report(
        "chunk.merge@example.com", _build_22, "chunk22.docx"
    )
    assert rep["parameter_count"] == 22

    res = client.post(f"/api/reports/{rep['report_id']}/explain", json={})
    assert res.status_code == 200
    body = res.json()
    assert len(body["explanation"]["parameters"]) == 22
    # Must reflect total 22 items (1 missing value + 1 missing ref range), NEVER chunk 1 count (16)
    assert "22 extracted" in body["explanation"]["summary"]
    assert "16 extracted" not in body["explanation"]["summary"]
    assert "1 item(s) have missing values" in body["explanation"]["summary"]
    assert "1 item(s) lack printed reference intervals" in body["explanation"]["summary"]

    # Verify GeminiProvider passes thinkingConfig=minimal on gemini-3* and falls back cleanly on 400
    seen_configs = []

    async def mock_gemini_fallback(*, url, headers, json_body):
        cfg = dict(json_body["generationConfig"])
        seen_configs.append(cfg)
        if "thinkingConfig" in cfg:
            raise ai_providers.ProviderCallError("bad_request", "Unsupported field", retryable=False)
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps(
                                    {
                                        "summary": "Gemini fallback check.",
                                        "parameters": [
                                            {
                                                "parameter": p["parameter"],
                                                "result": p["value"],
                                                "unit": p["unit"],
                                                "reference_range": p["reference_range"],
                                                "source_flag": p["result_flag"],
                                                "status": "within_range" if p["reference_range"] else "range_unavailable",
                                                "what_it_measures": "Measures analyte.",
                                                "simple_explanation": f"Reported {p['value']}.",
                                                "limitations": [],
                                            }
                                            for p in rep["parameters"][:1]
                                        ],
                                        "important_notes": [],
                                        "missing_information": [],
                                        "disclaimer": "Educational explanation only, not a diagnosis.",
                                    }
                                )
                            }
                        ]
                    }
                }
            ]
        }

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", mock_gemini_fallback)
    gp = GeminiProvider(api_key="test-key", model="gemini-3.5-flash-lite")
    single = asyncio.run(
        generate_report_explanation(
            user_id=user["id"],
            report_id=rep["report_id"],
            parameter=rep["parameters"][0]["parameter"],
            regenerate=True,
            providers_override=[gp],
        )
    )
    assert single.provider_used == "gemini"
    assert len(seen_configs) == 2
    assert seen_configs[0].get("thinkingConfig") == {"thinkingLevel": "minimal"}
    assert "thinkingConfig" not in seen_configs[1]
