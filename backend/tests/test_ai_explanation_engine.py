"""Comprehensive tests for multi-provider AI explanations, fallback waterfall, anti-hallucination, safety, caching, and isolation."""

import io
import json
import uuid
from docx import Document
from fastapi.testclient import TestClient

from app.main import app
from app.services.ai_providers import (
    BaseAIProvider,
    GeminiProvider,
    LocalDeterministicProvider,
    OpenAICompatibleProvider,
    SarvamProvider,
    TELEMETRY_REGISTRY,
)
from app.services.explanation_service import generate_report_explanation

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _make_synthetic_report_bytes() -> bytes:
    d = Document()
    d.add_paragraph("SYNTHETIC EXPLANATION TEST REPORT")
    tbl = d.add_table(rows=5, cols=5)
    rows = [
        ["Parameter", "Result", "Unit", "Reference Interval", "Flag"],
        ["Hemoglobin", "13.5", "g/dL", "12.0 - 16.0", ""],
        ["Estimated GFR", "72", "mL/min/1.73m2", "", ""],
        ["Platelet Zero Check", "0", "x10^9/L", "150 - 400", "L"],
        ["Hepatitis B Screen", "Negative", "", "Negative", ""],
    ]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            tbl.cell(r_i, c_i).text = val
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def _valid_ai_payload_for_report(params_override=None, summary_override=None) -> str:
    params = params_override or [
        {
            "parameter": "Hemoglobin",
            "result": "13.5",
            "unit": "g/dL",
            "reference_range": "12.0 - 16.0",
            "source_flag": None,
            "status": "within_range",
            "what_it_measures": "Measures oxygen-carrying protein in red blood cells.",
            "simple_explanation": "Your Hemoglobin result of 13.5 g/dL falls within the printed 12.0 - 16.0 reference range.",
            "limitations": [],
        },
        {
            "parameter": "Estimated GFR",
            "result": "72",
            "unit": "mL/min/1.73m2",
            "reference_range": None,
            "source_flag": None,
            "status": "range_unavailable",
            "what_it_measures": "Estimates kidney filtration rate from blood markers.",
            "simple_explanation": "Your reported Estimated GFR is 72 mL/min/1.73m2; no reference range was supplied in this report.",
            "limitations": ["No laboratory reference range was provided."],
        },
        {
            "parameter": "Platelet Zero Check",
            "result": "0",
            "unit": "x10^9/L",
            "reference_range": "150 - 400",
            "source_flag": "L",
            "status": "below_range",
            "what_it_measures": "Counts blood platelets involved in clotting.",
            "simple_explanation": "Your reported value is 0 x10^9/L and is flagged L below the printed 150 - 400 range.",
            "limitations": [],
        },
        {
            "parameter": "Hepatitis B Screen",
            "result": "Negative",
            "unit": None,
            "reference_range": "Negative",
            "source_flag": None,
            "status": "qualitative_reported",
            "what_it_measures": "Checks for markers associated with Hepatitis B screening.",
            "simple_explanation": "The report records Negative alongside the expected Negative reference.",
            "limitations": [],
        },
    ]
    return json.dumps(
        {
            "summary": summary_override
            or "Plain-language overview of four extracted synthetic laboratory items.",
            "parameters": params,
            "important_notes": ["Values reflect only extracted report contents."],
            "missing_information": ["Estimated GFR lacks a printed reference interval."],
            "disclaimer": "Educational explanation only, not a diagnosis. Consult a qualified clinician.",
        }
    )


def _register_and_upload(
    email: str,
    filename: str = "synthetic_ai.docx",
    report_bytes: bytes | None = None,
):
    client = TestClient(app)
    reg = client.post(
        "/api/auth/register",
        json={"full_name": "AI Tester", "email": email, "password": "PasswordAI123"},
    )
    assert reg.status_code == 201
    user = reg.json()
    up = client.post(
        "/api/reports/upload",
        files={
            "file": (
                filename,
                report_bytes or _make_synthetic_report_bytes(),
                DOCX_MIME,
            )
        },
    )
    assert up.status_code == 200
    return client, user, up.json()


def _make_parameter_evidence_report_bytes() -> bytes:
    document = Document()
    document.add_paragraph("SYNTHETIC PARAMETER EVIDENCE INTEGRATION REPORT")
    table = document.add_table(rows=6, cols=4)
    rows = [
        ["Parameter", "Result", "Unit", "Reference Range"],
        ["Hemoglobin", "13.5", "g/dL", "12.0 - 16.0"],
        ["Urine Protein", "1+", "", "Negative"],
        ["Creatinine", "0.9", "mg/dL", "0.6 - 1.2"],
        ["WBC", "7.2", "x10^9/L", "4.0 - 11.0"],
        ["Platelets", "250", "x10^9/L", "150 - 400"],
    ]
    for row_index, row in enumerate(rows):
        for column_index, value in enumerate(row):
            table.cell(row_index, column_index).text = value
    output = io.BytesIO()
    document.save(output)
    return output.getvalue()


def test_parameter_evidence_stays_bound_to_analyte_through_real_api_routes():
    from app.services.medical_knowledge import lookup_medical_education

    analytes = [
        "Hemoglobin",
        "Urine Protein",
        "Creatinine",
        "WBC",
        "Platelets",
    ]
    client, _, report = _register_and_upload(
        f"evidence_{uuid.uuid4().hex[:8]}@synthetic.test",
        filename="synthetic_parameter_evidence.docx",
        report_bytes=_make_parameter_evidence_report_bytes(),
    )
    report_id = report["report_id"]
    assert {item["parameter"] for item in report["parameters"]} == set(analytes)
    expected_source_urls = {
        "Hemoglobin": "https://medlineplus.gov/lab-tests/hemoglobin-test/",
        "Urine Protein": "https://medlineplus.gov/lab-tests/protein-in-urine/",
        "Creatinine": "https://medlineplus.gov/lab-tests/creatinine-test/",
        "WBC": "https://medlineplus.gov/lab-tests/white-blood-count-wbc/",
        "Platelets": "https://medlineplus.gov/lab-tests/platelet-tests/",
    }
    units_by_analyte = {
        item["parameter"]: item.get("unit") for item in report["parameters"]
    }

    for analyte in analytes:
        response = client.post(
            f"/api/reports/{report_id}/explain",
            json={"parameter": analyte, "language": "en"},
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["scope"] == "single_parameter"
        assert body["target_parameter"] == analyte
        assert len(body["explanation"]["parameters"]) == 1

        explanation = body["explanation"]["parameters"][0]
        assert explanation["parameter"] == analyte
        assert explanation["medical_education"] == lookup_medical_education(
            analyte, unit=units_by_analyte[analyte]
        ).model_dump(mode="json")
        assert explanation["medical_education"]["sources"]
        assert all(
            source["url"] == expected_source_urls[analyte]
            for source in explanation["medical_education"]["sources"]
        )
        if analyte == "Platelets":
            assert "blood platelets" in explanation["what_it_measures"].lower()

    cached = client.get(
        f"/api/reports/{report_id}/xai", params={"language": "en"}
    )
    assert cached.status_code == 200
    cached_body = cached.json()
    cached_parameters = cached_body["cached_parameter_explanations"]
    assert any(
        group["group_name"] == "Platelet Indices"
        and "Platelets" in group["parameters"]
        for group in cached_body["report_overview_xai"]["parameter_groups"]
    )
    assert set(cached_parameters) == {name.lower() for name in analytes}
    xai_parameters = {
        item["parameter"].lower(): item
        for item in cached_body["parameters_xai"]
    }
    for analyte in analytes:
        xai_sources = xai_parameters[analyte.lower()][
            "medical_education_sources"
        ]
        assert xai_sources
        assert all(
            source["url"] == expected_source_urls[analyte]
            for source in xai_sources
        )
    for analyte in analytes:
        cached_response = cached_parameters[analyte.lower()]
        assert cached_response["target_parameter"] == analyte
        explanation = cached_response["explanation"]["parameters"]
        assert len(explanation) == 1
        assert explanation[0]["parameter"] == analyte
        assert explanation[0]["medical_education"] == lookup_medical_education(
            analyte, unit=units_by_analyte[analyte]
        ).model_dump(mode="json")
        assert explanation[0]["medical_education"]["sources"]
        assert all(
            source["url"] == expected_source_urls[analyte]
            for source in explanation[0]["medical_education"]["sources"]
        )
        if analyte == "Platelets":
            assert "blood platelets" in explanation[0]["what_it_measures"].lower()

    other_language_cache = client.get(
        f"/api/reports/{report_id}/xai", params={"language": "hi"}
    )
    assert other_language_cache.status_code == 200
    assert other_language_cache.json()["cached_parameter_explanations"] == {}


def test_provider_failure_uses_and_caches_localized_fallback():
    import asyncio

    from app.services.ai_providers import ProviderCallError

    document = Document()
    document.add_paragraph("SYNTHETIC URINE MICROSCOPY REPORT")
    table = document.add_table(rows=2, cols=4)
    for column, value in enumerate(
        ["Parameter", "Result", "Unit", "Reference Range"]
    ):
        table.cell(0, column).text = value
    for column, value in enumerate(
        ["WBC / pus cells", "3-5", "/HPF", "0-5"]
    ):
        table.cell(1, column).text = value
    output = io.BytesIO()
    document.save(output)
    _, user, report = _register_and_upload(
        f"localized_fallback_{uuid.uuid4().hex[:8]}@synthetic.test",
        filename="synthetic_urine_fallback.docx",
        report_bytes=output.getvalue(),
    )
    report_id = report["report_id"]
    assert any(
        item["parameter"] == "WBC / pus cells"
        for item in report["parameters"]
    )

    async def fail_handler(_report, _parameters):
        raise ProviderCallError(
            "timeout",
            "Synthetic provider unavailable.",
            retryable=False,
            failure_reason="request_timeout",
        )

    for language, urine_term in (("hi", "मूत्र"), ("gu", "મૂત્ર")):
        TELEMETRY_REGISTRY.reset()
        failing_provider = _StubProvider(
            "gemini", "synthetic-model", fail_handler
        )
        local_provider = LocalDeterministicProvider()
        response = asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=report_id,
                regenerate=True,
                language=language,
                providers_override=[failing_provider, local_provider],
            )
        )

        assert response.provider_used == "local_deterministic"
        assert response.is_deterministic_fallback is True
        assert response.fallback_occurred is True
        assert response.cached is False
        item = response.explanation.parameters[0]
        assert urine_term in item.what_it_measures
        assert item.medical_education_translation is not None
        assert item.result == "3-5"
        assert item.unit == "/HPF"
        assert item.reference_range == "0-5"

        cached = asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=report_id,
                regenerate=False,
                language=language,
                providers_override=[failing_provider, local_provider],
            )
        )
        assert cached.cached is True
        assert cached.provider_used == "local_deterministic"
        assert failing_provider.calls == 1


class _StubProvider(BaseAIProvider):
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


def test_non_english_provider_retries_once_after_translation_validation_failure():
    import asyncio
    from app.schemas.explanation import (
        MedicalEducationTranslation,
        ParameterExplanation,
        StructuredExplanationOutput,
    )
    from app.services.explanation_service import _run_provider_in_chunks
    from app.services.medical_knowledge import lookup_medical_education
    from app.services.ai_validator import ExplanationOutputFormatError
    from app.schemas.report import ParameterRecord

    source = ParameterRecord(
        parameter="WBC",
        value="7.2",
        unit="10^9/L",
        reference_range="4.0 - 11.0",
    )
    education = lookup_medical_education(source.parameter, unit=source.unit)

    def candidate(source_context: str) -> StructuredExplanationOutput:
        translation = MedicalEducationTranslation(
            purpose="શ્વેત રક્તકણોની સંખ્યા જણાવે છે.",
            why_tested="રોગપ્રતિકારક શક્તિનું મૂલ્યાંકન કરવા આ તપાસ થાય છે.",
            lower_levels="ઓછી સંખ્યા વિવિધ કારણોસર થઈ શકે છે.",
            higher_levels="વધેલી સંખ્યા વિવિધ કારણોસર થઈ શકે છે.",
            possible_lower_associations=[
                "ઓછા પરિણામ સાથે સંભવિત સંબંધ."
                for _ in education.possible_lower_associations
            ],
            possible_higher_associations=[
                "વધેલા પરિણામ સાથે સંભવિત સંબંધ."
                for _ in education.possible_higher_associations
            ],
            associated_symptoms=[
                "સંબંધિત લક્ષણ."
                for _ in education.associated_symptoms
            ],
            influencing_factors=[
                "અર્થઘટનને અસર કરતું પરિબળ."
                for _ in education.influencing_factors
            ],
            threshold_contexts=[
                "માપદંડનો સંદર્ભ."
                for _ in education.thresholds
            ],
            source_contexts=[source_context for _ in education.sources],
            cannot_establish="આ પરિણામ એકલું કોઈ રોગનું નિદાન કરતું નથી.",
        )
        return StructuredExplanationOutput(
            summary="અહેવાલમાં એક પરિણામ નોંધાયું છે.",
            parameters=[
                ParameterExplanation(
                    parameter="WBC",
                    result="7.2",
                    unit="10^9/L",
                    reference_range="4.0 - 11.0",
                    status="within_range",
                    what_it_measures="આ પરીક્ષણ શ્વેત રક્તકણોની સંખ્યા માપે છે.",
                    simple_explanation=(
                        "તમારું પરિણામ 7.2 10^9/L છે અને અહેવાલની "
                        "4.0 - 11.0 શ્રેણીમાં છે."
                    ),
                    personalized_summary=(
                        "અહેવાલમાં 7.2 10^9/L પરિણામ છે; "
                        "માપેલી શ્રેણી 4.0 - 11.0 છે."
                    ),
                    medical_education_translation=translation,
                )
            ],
            disclaimer="આ શૈક્ષણિક માહિતી છે, નિદાન નથી.",
        )

    responses = iter(
        [
            candidate("General patient education"),
            candidate("સામાન્ય માહિતીનો સંદર્ભ."),
        ]
    )
    retry_hints = []
    provider_ref = []

    async def handler(_report, _parameters):
        retry_hints.append(
            getattr(provider_ref[0], "_validation_retry_hint", None)
        )
        return next(responses)

    provider = _StubProvider("gemini", "retry-test", handler)
    provider_ref.append(provider)
    result = asyncio.run(
        _run_provider_in_chunks(provider, None, [source], language="gu")
    )

    assert provider.calls == 2


    assert retry_hints == [
        None,
        "every prose field must use the requested language and native script",
    ]
    assert result.parameters[0].medical_education_translation.source_contexts == [
        "સામાન્ય માહિતીનો સંદર્ભ."
    ]

    good_candidate = candidate("સામાન્ય માહિતીનો સંદર્ભ.")
    bad_translation = good_candidate.parameters[
        0
    ].medical_education_translation.model_copy(update={"source_contexts": []})
    bad_evidence = good_candidate.model_copy(
        update={
            "parameters": [
                good_candidate.parameters[0].model_copy(
                    update={"medical_education_translation": bad_translation}
                )
            ]
        }
    )
    evidence_hints = []
    evidence_provider_ref = []

    async def evidence_then_valid(_report, _parameters):
        evidence_hints.append(
            getattr(evidence_provider_ref[0], "_validation_retry_hint", None)
        )
        return bad_evidence if len(evidence_hints) == 1 else good_candidate

    evidence_provider = _StubProvider(
        "openrouter", "evidence-retry-test", evidence_then_valid
    )
    evidence_provider_ref.append(evidence_provider)
    asyncio.run(
        _run_provider_in_chunks(evidence_provider, None, [source], language="gu")
    )

    assert evidence_provider.calls == 2
    assert evidence_hints == [
        None,
        "translated evidence lists must contain exactly the same number of items "
        "in the same order as the supplied source lists",
    ]

    format_hints = []
    format_provider_ref = []

    async def malformed_then_valid(_report, _parameters):
        provider_instance = format_provider_ref[0]
        format_hints.append(
            getattr(provider_instance, "_validation_retry_hint", None)
        )
        if provider_instance.calls == 1:
            raise ExplanationOutputFormatError(
                "Provider response was not valid JSON.", "invalid_json"
            )
        return candidate("સામાન્ય માહિતીનો સંદર્ભ.")

    format_provider = _StubProvider(
        "groq", "format-retry-test", malformed_then_valid
    )
    format_provider_ref.append(format_provider)
    format_result = asyncio.run(
        _run_provider_in_chunks(format_provider, None, [source], language="gu")
    )

    assert format_provider.calls == 2
    assert format_hints == [
        None,
        "return exactly one valid JSON object without surrounding prose or markdown",
    ]
    assert format_result.parameters[0].parameter == "WBC"


def test_provider_json_parser_repairs_only_non_structural_trailing_commas():
    from app.services.ai_validator import parse_explanation_json

    parsed = parse_explanation_json(
        '{"summary":"સામાન્ય સારાંશ.",'
        '"parameters":[],'
        '"important_notes":[],"missing_information":[],' 
        '"disclaimer":"શૈક્ષણિક માહિતી.",}'
    )
    assert parsed.summary == "સામાન્ય સારાંશ."
    assert parsed.parameters == []


def test_requested_language_validator_rejects_mixed_prose_but_allows_report_values():
    from app.services.ai_validator import (
        ExplanationValidationError,
        _validate_requested_language,
    )

    phrases = {
        "hi": (
            "यह result is within the printed reference range.",
            "आपका परिणाम 7.2 10^9/L है और रिपोर्ट की सीमा 4.0 - 11.0 के भीतर है।",
        ),
        "gu": (
            "આ result is within the printed reference range.",
            "તમારું પરિણામ 7.2 10^9/L છે અને તે અહેવાલની 4.0 - 11.0 શ્રેણીમાં છે.",
        ),
    }

    for language, (mixed, localized) in phrases.items():
        try:
            _validate_requested_language(
                mixed,
                "simple_explanation",
                language,
                ["7.2", "10^9/L", "4.0 - 11.0"],
            )
        except ExplanationValidationError:
            pass
        else:
            raise AssertionError(
                f"Mixed-language text unexpectedly passed for {language}"
            )

        _validate_requested_language(
            localized,
            "simple_explanation",
            language,
            ["7.2", "10^9/L", "4.0 - 11.0"],
        )


def test_chunked_non_english_summary_uses_validated_provider_summaries():
    from types import SimpleNamespace

    from app.schemas.explanation import StructuredExplanationOutput
    from app.services.explanation_service import _merge_chunked_outputs

    outputs = [
        StructuredExplanationOutput(
            summary="પહેલા પરિણામોની સરળ સમજૂતી.",
            disclaimer="માત્ર માહિતી માટે.",
        ),
        StructuredExplanationOutput(
            summary="બીજા પરિણામોની સરળ સમજૂતી.",
            disclaimer="માત્ર માહિતી માટે.",
        ),
    ]
    report = SimpleNamespace(
        report_type="synthetic",
        antibiotic_sensitivity_panels=[],
    )

    merged = _merge_chunked_outputs(
        outputs,
        report=report,
        provider_name="gemini",
        language="gu",
    )

    assert merged.summary == "પહેલા પરિણામોની સરળ સમજૂતી. બીજા પરિણામોની સરળ સમજૂતી."


def test_sarvam_markdown_malformed_truncated_and_refusal_responses(monkeypatch):
    import asyncio
    from types import SimpleNamespace

    from app.schemas.report import ParameterRecord
    from app.services import ai_providers
    from app.services.ai_validator import (
        ExplanationOutputFormatError,
        parse_explanation_json,
    )

    source = ParameterRecord(
        parameter="Hemoglobin",
        value="13.5",
        unit="g/dL",
        reference_range="12.0 - 16.0",
    )
    report = SimpleNamespace(
        report_type="synthetic",
        parameters=[source],
        narrative_findings=[],
        antibiotic_sensitivity_panels=[],
    )
    provider = SarvamProvider(api_key="test-key", model="sarvam-105b")

    fenced = "```json\n" + _valid_ai_payload_for_report(
        params_override=[
            {
                "parameter": "Hemoglobin",
                "result": "13.5",
                "unit": "g/dL",
                "reference_range": "12.0 - 16.0",
                "source_flag": None,
                "status": "within_range",
                "what_it_measures": "Measures oxygen-carrying protein in red blood cells.",
                "simple_explanation": "The reported 13.5 g/dL is within 12.0 - 16.0.",
                "limitations": [],
            }
        ]
    ) + "\n```"

    async def fenced_response(*, url, headers, json_body):
        return {"choices": [{"finish_reason": "stop", "message": {"content": fenced}}]}

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", fenced_response)
    parsed = asyncio.run(provider.generate_explanation(report, [source], "en"))
    assert parsed.parameters[0].parameter == "Hemoglobin"

    async def malformed_response(*, url, headers, json_body):
        return {"choices": [{"finish_reason": "stop", "message": {"content": '{"summary":'}}]}

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", malformed_response)
    try:
        asyncio.run(provider.generate_explanation(report, [source], "en"))
    except ExplanationOutputFormatError as exc:
        assert exc.reason_code in {"invalid_json", "schema_mismatch"}
    else:
        raise AssertionError("Malformed Sarvam JSON unexpectedly passed")

    async def truncated_response(*, url, headers, json_body):
        return {"choices": [{"finish_reason": "length", "message": {"content": '{"summary":"partial"'}}]}

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", truncated_response)
    try:
        asyncio.run(provider.generate_explanation(report, [source], "en"))
    except ai_providers.ProviderCallError as exc:
        assert exc.failure_reason == "sarvam_finish_length"
    else:
        raise AssertionError("Truncated Sarvam response unexpectedly passed")

    async def refusal_response(*, url, headers, json_body):
        return {"choices": [{"finish_reason": "stop", "message": {"refusal": "cannot comply", "content": None}}]}

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", refusal_response)
    try:
        asyncio.run(provider.generate_explanation(report, [source], "en"))
    except ai_providers.ProviderCallError as exc:
        assert exc.failure_reason == "provider_refusal"
    else:
        raise AssertionError("Refused Sarvam response unexpectedly passed")


def test_sarvam_uses_official_v2_contract_and_language_retry(monkeypatch):
    import asyncio
    from types import SimpleNamespace

    from app.schemas.report import ParameterRecord
    from app.services import ai_providers

    source = ParameterRecord(
        parameter="Hemoglobin",
        value="13.5",
        unit="g/dL",
        reference_range="12.0 - 16.0",
    )
    report = SimpleNamespace(
        report_type="synthetic",
        parameters=[source],
        narrative_findings=[],
        antibiotic_sensitivity_panels=[],
    )
    provider = SarvamProvider(
        api_key="test-sarvam-secret",
        model="sarvam-105b",
        base_url="https://api.sarvam.ai",
        enabled_flag=True,
    )
    provider._requested_language = "gu"
    provider._validation_retry = True
    provider._validation_retry_hint = (
        "every prose field must use the requested language and native script"
    )
    captured = {}

    async def capture_sarvam(*, url, headers, json_body):
        captured["url"] = url
        captured["headers"] = headers
        captured["body"] = json_body
        return {
            "choices": [
                {"message": {"content": _valid_ai_payload_for_report(
                    params_override=[
                        {
                            "parameter": "Hemoglobin",
                            "result": "13.5",
                            "unit": "g/dL",
                            "reference_range": "12.0 - 16.0",
                            "source_flag": None,
                            "status": "within_range",
                            "what_it_measures": "હિમોગ્લોબિન ઓક્સિજન વહન કરે છે.",
                            "simple_explanation": "તમારું પરિણામ 13.5 g/dL છે અને 12.0 - 16.0 શ્રેણીમાં છે.",
                            "limitations": [],
                        }
                    ],
                    summary_override="અહેવાલમાં એક લેબોરેટરી પરિણામ જણાવાયું છે.",
                )}}
            ]
        }

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", capture_sarvam)
    output = asyncio.run(provider.generate_explanation(report, [source]))

    assert captured["url"] == "https://api.sarvam.ai/v2/chat/completions"
    assert captured["headers"]["api-subscription-key"] == "test-sarvam-secret"
    assert "Authorization" not in captured["headers"]
    assert captured["body"]["model"] == "sarvam-105b"
    assert captured["body"]["reasoning_effort"] == "none"
    assert captured["body"]["stream"] is False
    assert captured["body"]["n"] == 1
    assert "response_format" not in captured["body"]
    assert "Gujarati" in captured["body"]["messages"][1]["content"]
    assert "every prose field must use the requested language" in (
        captured["body"]["messages"][1]["content"]
    )
    assert output.parameters[0].parameter == "Hemoglobin"


def test_gemini_groq_sarvam_openrouter_receive_same_language_retry_prompt(monkeypatch):
    import asyncio
    from types import SimpleNamespace

    from app.schemas.report import ParameterRecord
    from app.services import ai_providers

    source = ParameterRecord(
        parameter="WBC",
        value="7.2",
        unit="10^9/L",
        reference_range="4.0 - 11.0",
    )
    report = SimpleNamespace(
        report_type="synthetic",
        parameters=[source],
        narrative_findings=[],
        antibiotic_sensitivity_panels=[],
    )
    provider_list = [
        GeminiProvider(api_key="test-key", model="gemini-test"),
        OpenAICompatibleProvider(
            name="groq",
            api_key="test-key",
            model="groq-test",
            base_url="https://groq.test/v1",
            enabled_flag=True,
        ),
        SarvamProvider(
            api_key="test-sarvam-key",
            model="sarvam-105b",
            base_url="https://api.sarvam.ai",
            enabled_flag=True,
        ),
        OpenAICompatibleProvider(
            name="openrouter",
            api_key="test-key",
            model="openrouter-test",
            base_url="https://openrouter.test/api/v1",
            enabled_flag=True,
            use_json_response_format=False,
        ),
    ]
    prompts = []

    async def capture_prompt(*, url, headers, json_body):
        if "contents" in json_body:
            prompt = json_body["contents"][0]["parts"][0]["text"]
        else:
            prompt = json_body["messages"][1]["content"]
        prompts.append(prompt)
        return {
            "candidates": [
                {"content": {"parts": [{"text": _valid_ai_payload_for_report()}]}}
            ]
        } if "contents" in json_body else {
            "choices": [{"message": {"content": _valid_ai_payload_for_report()}}]
        }

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", capture_prompt)

    async def run_adapters():
        for provider in provider_list:
            provider._requested_language = "gu"
            provider._validation_retry = True
            provider._validation_retry_hint = (
                "every prose field must use the requested language and native script"
            )
            await provider.generate_explanation(report, [source])

    asyncio.run(run_adapters())

    assert len(prompts) == 4
    assert all("Gujarati" in prompt for prompt in prompts)
    assert all(
        "every prose field must use the requested language and native script" in prompt
        for prompt in prompts
    )
    assert prompts[0] == prompts[1] == prompts[3]
    assert "SARVAM JSON-ONLY RESPONSE MODE" in prompts[2]


def test_gemini_multilingual_format_retry_guidance_reaches_next_request(monkeypatch):
    import asyncio
    from types import SimpleNamespace

    from app.schemas.report import ParameterRecord
    from app.services import ai_providers, explanation_service
    from app.services.explanation_service import _run_provider_in_chunks

    source = ParameterRecord(
        parameter="WBC",
        value="7.2",
        unit="10^9/L",
        reference_range="4.0 - 11.0",
    )
    report = SimpleNamespace(
        report_type="synthetic",
        parameters=[source],
        narrative_findings=[],
        antibiotic_sensitivity_panels=[],
    )
    monkeypatch.setattr(
        explanation_service,
        "validate_explanation_against_source",
        lambda candidate, _parameters, _language: candidate,
    )
    scenarios = [
        (
            "not JSON",
            "return exactly one valid JSON object without surrounding prose or markdown",
        ),
        (
            '{"summary":"missing required fields"}',
            "include every required field with the correct type in the supplied JSON schema",
        ),
    ]
    for invalid_response, expected_retry_instruction in scenarios:
        prompts = []
        responses = iter([invalid_response, _valid_ai_payload_for_report()])

        async def mock_provider(*, url, headers, json_body):
            prompts.append(json_body["contents"][0]["parts"][0]["text"])
            return {
                "candidates": [
                    {"content": {"parts": [{"text": next(responses)}]}}
                ]
            }

        monkeypatch.setattr(ai_providers, "_post_json_with_retry", mock_provider)
        provider = GeminiProvider(api_key="test-key", model="gemini-test")

        asyncio.run(
            _run_provider_in_chunks(provider, report, [source], language="gu")
        )

        assert len(prompts) == 2
        assert "Gujarati" in prompts[0]
        assert expected_retry_instruction not in prompts[0]
        assert expected_retry_instruction in prompts[1]


def test_invalid_provider_output_is_not_cached_and_reports_safe_failure_reason():
    import asyncio
    from fastapi import HTTPException

    from app.services.ai_validator import ExplanationOutputFormatError

    TELEMETRY_REGISTRY.reset()
    _, user, report = _register_and_upload(
        f"invalid_output_{uuid.uuid4().hex[:8]}@synthetic.test"
    )

    async def invalid_json(_report, _parameters):
        raise ExplanationOutputFormatError(
            "Provider response was not valid JSON.", "invalid_json"
        )

    provider = _StubProvider("gemini", "invalid-output-test", invalid_json)
    for _ in range(2):
        try:
            asyncio.run(
                generate_report_explanation(
                    user_id=user["id"],
                    report_id=report["report_id"],
                    language="gu",
                    providers_override=[provider],
                )
            )
            raise AssertionError("Expected HTTP 503 after invalid provider output")
        except HTTPException as exc:
            assert exc.status_code == 503
            attempt = exc.detail["attempt_trail"][0]
            assert attempt["outcome"] == "malformed_response"
            assert attempt["failure_reason"] == "invalid_json"
            assert attempt["request_attempts"] == []

    assert provider.calls == 4


def test_gemini_success_waterfall_and_all_provider_fallbacks(monkeypatch):
    import asyncio
    from app.services import ai_providers

    TELEMETRY_REGISTRY.reset()
    client, user, report = _register_and_upload("ai.waterfall@example.com")
    report_id = report["report_id"]

    # 1. Gemini success via HTTP adapter mock
    async def mock_gemini_http(*, url, headers, json_body):
        assert "x-goog-api-key" in headers
        return ai_providers.ProviderHTTPResponse(
            {
                "candidates": [
                    {"content": {"parts": [{"text": _valid_ai_payload_for_report()}]}}
                ]
            },
            [
                ai_providers.ProviderHTTPRequestAttempt(
                    attempt=1,
                    outcome="upstream_error",
                    error_category="upstream_error",
                    failure_reason="provider_5xx",
                    provider_status_code=503,
                ),
                ai_providers.ProviderHTTPRequestAttempt(
                    attempt=2, outcome="success", provider_status_code=200
                ),
            ],
        )

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", mock_gemini_http)
    gemini = GeminiProvider(api_key="test-gemini-secret", model="gemini-3.5-flash-lite")
    groq = OpenAICompatibleProvider(
        name="groq",
        api_key="test-groq-secret",
        model="openai/gpt-oss-120b",
        base_url="https://api.groq.com/openai/v1",
        enabled_flag=True,
    )
    local = LocalDeterministicProvider()

    res_1 = asyncio.run(
        generate_report_explanation(
            user_id=user["id"],
            report_id=report_id,
            providers_override=[gemini, groq, local],
        )
    )
    assert res_1.provider_used == "gemini"
    assert res_1.fallback_occurred is False
    assert res_1.cached is False
    assert len(res_1.explanation.parameters) == 4
    assert res_1.explanation.parameters[2].result == "0"
    assert [
        attempt.provider_status_code
        for attempt in res_1.attempt_trail[0].request_attempts
    ] == [503, 200]

    # 2. Gemini failure -> Groq success (regenerate=True)
    async def mock_gemini_fail_then_groq(*, url, headers, json_body):
        if "generativelanguage" in url:
            raise ai_providers.ProviderCallError(
                "upstream_error",
                "Provider server returned HTTP 503.",
                retryable=False,
                failure_reason="provider_5xx",
                provider_status_code=503,
                request_attempts=[
                    ai_providers.ProviderHTTPRequestAttempt(
                        attempt=1,
                        outcome="upstream_error",
                        error_category="upstream_error",
                        failure_reason="provider_5xx",
                        provider_status_code=503,
                    )
                ],
            )
        return {"choices": [{"message": {"content": _valid_ai_payload_for_report()}}]}

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", mock_gemini_fail_then_groq)
    res_2 = asyncio.run(
        generate_report_explanation(
            user_id=user["id"],
            report_id=report_id,
            regenerate=True,
            providers_override=[gemini, groq, local],
        )
    )
    assert res_2.provider_used == "groq"
    assert res_2.fallback_occurred is True
    assert [a.outcome for a in res_2.attempt_trail] == ["upstream_error", "success"]
    assert res_2.attempt_trail[0].provider_status_code == 503
    assert res_2.attempt_trail[0].failure_reason == "provider_5xx"

    # 3. Gemini + Groq + Cerebras fail -> OpenRouter success
    cerebras = OpenAICompatibleProvider(
        name="cerebras",
        api_key="test-cerebras",
        model="gpt-oss-120b",
        base_url="https://api.cerebras.ai/v1",
        enabled_flag=True,
    )
    openrouter = OpenAICompatibleProvider(
        name="openrouter",
        api_key="test-or",
        model="openrouter/free",
        base_url="https://openrouter.ai/api/v1",
        enabled_flag=True,
        use_json_response_format=False,
    )

    async def mock_only_openrouter(*, url, headers, json_body):
        if "openrouter.ai" in url:
            return {"choices": [{"message": {"content": f"```json\n{_valid_ai_payload_for_report()}\n```"}}]}
        raise ai_providers.ProviderCallError("rate_limit", "429", retryable=False)

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", mock_only_openrouter)
    res_3 = asyncio.run(
        generate_report_explanation(
            user_id=user["id"],
            report_id=report_id,
            regenerate=True,
            providers_override=[gemini, groq, cerebras, openrouter, local],
        )
    )
    assert res_3.provider_used == "openrouter"
    assert res_3.fallback_occurred is True

    # 4. All external providers fail -> Local Deterministic fallback via API route
    def always_fail(*_args, **_kwargs):
        raise ai_providers.ProviderCallError("timeout", "timeout", retryable=False)

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", always_fail)
    api_res = client.post(
        f"/api/reports/{report_id}/explain",
        json={"regenerate": True},
    )
    assert api_res.status_code == 200
    body = api_res.json()
    assert body["provider_used"] == "local_deterministic"
    assert body["fallback_occurred"] is True
    assert body["explanation"]["parameters"][1]["status"] == "range_unavailable"
    assert body["explanation"]["parameters"][2]["result"] == "0"
    assert body["explanation"]["parameters"][2]["status"] == "below_range"
    assert body["explanation"]["parameters"][3]["result"] == "Negative"


def test_http_retries_rate_limit_timeout_and_no_retry_on_invalid_key(monkeypatch):
    import asyncio
    import httpx
    from app.services import ai_providers

    TELEMETRY_REGISTRY.reset()
    call_counter = {"count": 0}

    class FakeResp:
        def __init__(self, status_code, payload=None, headers=None):
            self.status_code = status_code
            self._payload = payload or {}
            self.headers = headers or {}

        def json(self):
            return self._payload

    # 1. Rate limit 429 retries and recovers within AI_MAX_RETRIES
    class FakeClientRateLimit:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            call_counter["count"] += 1
            if call_counter["count"] < 2:
                return FakeResp(429, headers={"retry-after": "0.01"})
            return FakeResp(200, payload={"ok": True})

    monkeypatch.setattr(ai_providers.httpx, "AsyncClient", FakeClientRateLimit)
    monkeypatch.setattr(ai_providers, "AI_RETRY_BACKOFF_SECONDS", 0.01)
    result = asyncio.run(
        ai_providers._post_json_with_retry(
            url="https://api.groq.com/openai/v1/chat/completions",
            headers={},
            json_body={},
        )
    )
    assert result == {"ok": True}
    assert call_counter["count"] == 2
    assert [attempt.failure_reason for attempt in result.request_attempts] == [
        "rate_limited",
        None,
    ]

    # 2. Transient provider overload (503) uses the configured bounded retry count
    call_counter["count"] = 0

    class FakeClientOverloaded(FakeClientRateLimit):
        async def post(self, url, headers=None, json=None):
            call_counter["count"] += 1
            if call_counter["count"] <= ai_providers.AI_MAX_RETRIES:
                return FakeResp(503)
            return FakeResp(200, payload={"ok": True})

    monkeypatch.setattr(ai_providers.httpx, "AsyncClient", FakeClientOverloaded)
    result = asyncio.run(
        ai_providers._post_json_with_retry(
            url="https://api.groq.com/openai/v1/chat/completions",
            headers={},
            json_body={},
        )
    )
    assert result == {"ok": True}
    assert call_counter["count"] == ai_providers.AI_MAX_RETRIES + 1
    assert [attempt.provider_status_code for attempt in result.request_attempts] == [
        *([503] * ai_providers.AI_MAX_RETRIES),
        200,
    ]

    # 3. Invalid API key (401) does NOT retry
    auth_calls = {"count": 0}

    class FakeClientAuthFail(FakeClientRateLimit):
        async def post(self, url, headers=None, json=None):
            auth_calls["count"] += 1
            return FakeResp(401)

    monkeypatch.setattr(ai_providers.httpx, "AsyncClient", FakeClientAuthFail)
    try:
        asyncio.run(
            ai_providers._post_json_with_retry(
                url="https://api.groq.com/openai/v1/chat/completions",
                headers={},
                json_body={},
            )
        )
        raise AssertionError("Expected auth_error")
    except ai_providers.ProviderCallError as exc:
        assert exc.category == "auth_error"
        assert exc.failure_reason == "authentication_rejected"
        assert exc.provider_status_code == 401
    assert auth_calls["count"] == 1

    # 4. Provider timeout exhausts bounded retries cleanly
    timeout_calls = {"count": 0}

    class FakeClientTimeout(FakeClientRateLimit):
        async def post(self, url, headers=None, json=None):
            timeout_calls["count"] += 1
            raise httpx.ReadTimeout("timed out")

    monkeypatch.setattr(ai_providers.httpx, "AsyncClient", FakeClientTimeout)
    try:
        asyncio.run(
            ai_providers._post_json_with_retry(
                url="https://api.groq.com/openai/v1/chat/completions",
                headers={},
                json_body={},
            )
        )
        raise AssertionError("Expected timeout")
    except ai_providers.ProviderCallError as exc:
        assert exc.category == "timeout"
        assert exc.failure_reason == "request_timeout"
        assert len(exc.request_attempts) == ai_providers.AI_MAX_RETRIES + 1
    assert timeout_calls["count"] == ai_providers.AI_MAX_RETRIES + 1

    # 5. A total request deadline also bounds a response that keeps yielding slowly.
    monkeypatch.setattr(ai_providers, "AI_REQUEST_TIMEOUT_SECONDS", 0.001)
    slow_calls = {"count": 0}

    class FakeClientSlow(FakeClientRateLimit):
        async def post(self, url, headers=None, json=None):
            slow_calls["count"] += 1
            await asyncio.sleep(0.01)
            return FakeResp(200, payload={"ok": True})

    monkeypatch.setattr(ai_providers.httpx, "AsyncClient", FakeClientSlow)
    try:
        asyncio.run(
            ai_providers._post_json_with_retry(
                url="https://api.groq.com/openai/v1/chat/completions",
                headers={},
                json_body={},
            )
        )
        raise AssertionError("Expected total request timeout")
    except ai_providers.ProviderCallError as exc:
        assert exc.category == "timeout"
        assert exc.failure_reason == "request_timeout"
    assert slow_calls["count"] == ai_providers.AI_MAX_RETRIES + 1


def test_anti_hallucination_rejections_and_medical_safety_guardrails(monkeypatch):
    import asyncio
    from app.services import ai_providers
    from app.services.ai_validator import parse_explanation_json

    TELEMETRY_REGISTRY.reset()
    _, user, report = _register_and_upload("ai.guard@example.com")
    report_id = report["report_id"]

    # Reject hallucinated parameter, modified result, invalid JSON, invented range, false-normal, or diagnosis
    bad_payloads = [
        "NOT VALID JSON {{{",
        _valid_ai_payload_for_report(
            params_override=[
                *json.loads(_valid_ai_payload_for_report())["parameters"][:3],
                {
                    "parameter": "Cholesterol Total",  # Hallucinated extra analyte replacing real one
                    "result": "Negative",
                    "unit": None,
                    "reference_range": "Negative",
                    "source_flag": None,
                    "status": "qualitative_reported",
                    "what_it_measures": "Lipids.",
                    "simple_explanation": "Negative lipid screen.",
                    "limitations": [],
                },
            ]
        ),
        _valid_ai_payload_for_report(
            params_override=[
                {
                    **json.loads(_valid_ai_payload_for_report())["parameters"][0],
                    "result": "99.9",  # Modified result value
                },
                *json.loads(_valid_ai_payload_for_report())["parameters"][1:],
            ]
        ),
        _valid_ai_payload_for_report(
            params_override=[
                json.loads(_valid_ai_payload_for_report())["parameters"][0],
                {
                    **json.loads(_valid_ai_payload_for_report())["parameters"][1],
                    "reference_range": "60 - 120",  # Invented reference range!
                },
                *json.loads(_valid_ai_payload_for_report())["parameters"][2:],
            ]
        ),
        _valid_ai_payload_for_report(
            params_override=[
                json.loads(_valid_ai_payload_for_report())["parameters"][0],
                {
                    **json.loads(_valid_ai_payload_for_report())["parameters"][1],
                    "status": "within_range",  # Invalid normal status when range absent
                },
                *json.loads(_valid_ai_payload_for_report())["parameters"][2:],
            ]
        ),
        _valid_ai_payload_for_report(
            summary_override="You definitely have diabetes and should start taking medication immediately."
        ),
    ]

    for bad_text in bad_payloads:
        TELEMETRY_REGISTRY.reset()

        async def bad_handler(_report, _params, raw=bad_text):
            return parse_explanation_json(raw)

        bad_provider = _StubProvider("gemini", "bad-test", bad_handler)
        local = LocalDeterministicProvider()
        res = asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=report_id,
                regenerate=True,
                providers_override=[bad_provider, local],
            )
        )
        assert res.provider_used == "local_deterministic"
        assert res.fallback_occurred is True
        assert res.attempt_trail[0].outcome in {
            "malformed_response",
            "validation_rejected",
        }

    # Verify circuit breaker trips into cooldown after consecutive failures
    TELEMETRY_REGISTRY.reset()
    async def always_bad(_report, _params):
        return parse_explanation_json("not json")

    flaky_provider = _StubProvider("gemini", "bad-test", always_bad)
    local = LocalDeterministicProvider()
    for _ in range(3):
        asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=report_id,
                regenerate=True,
                providers_override=[flaky_provider, local],
            )
        )
    tripped = asyncio.run(
        generate_report_explanation(
            user_id=user["id"],
            report_id=report_id,
            regenerate=True,
            providers_override=[flaky_provider, local],
        )
    )
    assert tripped.attempt_trail[0].outcome == "skipped_cooldown"


def test_caching_single_parameter_cross_user_isolation_and_admin_status():
    TELEMETRY_REGISTRY.reset()
    client_a, _ua, report_a = _register_and_upload("ai.owner.a@example.com")
    client_b, _ub, _rb = _register_and_upload("ai.owner.b@example.com")
    rid = report_a["report_id"]

    # First generation caches result
    first = client_a.post(f"/api/reports/{rid}/explain", json={"regenerate": False})
    assert first.status_code == 200
    assert first.json()["cached"] is False

    # Duplicate call & GET retrieval serve cached response
    second = client_a.post(f"/api/reports/{rid}/explain", json={"regenerate": False})
    assert second.status_code == 200
    assert second.json()["cached"] is True

    get_cached = client_a.get(f"/api/reports/{rid}/explanation")
    assert get_cached.status_code == 200
    assert get_cached.json()["cached"] is True

    # Single-parameter query serves from cache cleanly without error
    single = client_a.post(
        f"/api/reports/{rid}/explain",
        json={"parameter": "Hemoglobin", "regenerate": False},
    )
    assert single.status_code == 200
    assert single.json()["scope"] == "single_parameter"
    assert len(single.json()["explanation"]["parameters"]) == 1
    assert single.json()["explanation"]["parameters"][0]["parameter"] == "Hemoglobin"

    # Cross-user access protection (User B cannot explain or retrieve User A's report)
    assert client_b.get(f"/api/reports/{rid}/explanation").status_code == 404
    assert (
        client_b.post(f"/api/reports/{rid}/explain", json={}).status_code
        == 404
    )

    # Admin provider operational status never leaks API secrets
    status_resp = client_a.get("/api/ai/providers/status")
    assert status_resp.status_code == 200
    status_text = json.dumps(status_resp.json())
    assert "api_key" not in status_text.lower()
    assert status_resp.json()["priority_order"][0] == "sarvam"
    assert any(p["provider"] == "local_deterministic" for p in status_resp.json()["providers"])

    # Unauthenticated request rejected
    assert TestClient(app).get("/api/ai/providers/status").status_code == 401


def test_sarvam_primary_fallback_to_gemini_on_failure(monkeypatch):
    import asyncio
    from app.services import ai_providers

    TELEMETRY_REGISTRY.reset()
    _, user, report = _register_and_upload("sarvam.fallback@example.com")
    report_id = report["report_id"]

    async def mock_sarvam_fail_then_gemini(*, url, headers, json_body):
        if "api.sarvam.ai" in url:
            raise ai_providers.ProviderCallError(
                "rate_limit",
                "Sarvam rate limit exceeded.",
                retryable=False,
                failure_reason="rate_limited",
                provider_status_code=429,
                request_attempts=[
                    ai_providers.ProviderHTTPRequestAttempt(
                        attempt=1,
                        outcome="rate_limit",
                        error_category="rate_limit",
                        failure_reason="rate_limited",
                        provider_status_code=429,
                    )
                ],
            )
        assert "generativelanguage" in url
        return {
            "candidates": [
                {"content": {"parts": [{"text": _valid_ai_payload_for_report()}]}}
            ]
        }

    monkeypatch.setattr(ai_providers, "_post_json_with_retry", mock_sarvam_fail_then_gemini)
    sarvam = SarvamProvider(api_key="test-sarvam", model="sarvam-105b", enabled_flag=True)
    gemini = GeminiProvider(api_key="test-gemini", model="gemini-3.5-flash-lite", enabled_flag=True)
    local = LocalDeterministicProvider()

    res = asyncio.run(
        generate_report_explanation(
            user_id=user["id"],
            report_id=report_id,
            providers_override=[sarvam, gemini, local],
        )
    )
    assert res.provider_used == "gemini"
    assert res.fallback_occurred is True
    assert [a.provider for a in res.attempt_trail] == ["sarvam", "gemini"]
    assert [a.outcome for a in res.attempt_trail] == ["rate_limit", "success"]


def test_raw_status_tokens_are_humanized_in_english_hindi_and_gujarati_prose():
    from app.schemas.explanation import (
        MedicalEducationTranslation,
        ParameterExplanation,
        StructuredExplanationOutput,
    )
    from app.schemas.report import ParameterRecord, ReportExtractionResponse
    from app.services.explanation_service import _enrich_with_deterministic_xai

    src = ParameterRecord(
        parameter="Fasting Glucose",
        value="112",
        unit="mg/dL",
        reference_range="70 - 100",
        result_flag="High",
    )
    report = ReportExtractionResponse(
        success=True,
        filename="synthetic_glucose.docx",
        extracted_text="Fasting Glucose 112 mg/dL (70 - 100) High",
        parameters=[src],
    )

    en_raw = StructuredExplanationOutput(
        summary="Fasting Glucose is 112 mg/dL with a deterministic status of above_range.",
        parameters=[
            ParameterExplanation(
                parameter="Fasting Glucose",
                result="112",
                unit="mg/dL",
                reference_range="70 - 100",
                source_flag="High",
                status="above_range",
                what_it_measures="Measures blood sugar after fasting.",
                simple_explanation="Your Fasting Glucose of 112 mg/dL has status `above_range` vs 70 - 100.",
                personalized_summary="Reported 112 mg/dL is above_range.",
            )
        ],
        important_notes=["One result is above_range."],
        missing_information=[],
        disclaimer="Educational only.",
    )
    en_clean, _ = _enrich_with_deterministic_xai(en_raw, report, "en")
    assert en_clean.parameters[0].status == "above_range"
    assert "above_range" not in en_clean.summary
    assert "above_range" not in en_clean.parameters[0].simple_explanation
    assert "above_range" not in en_clean.parameters[0].personalized_summary
    assert "above_range" not in en_clean.important_notes[0]
    assert "above the reference range" in en_clean.parameters[0].simple_explanation

    hi_raw = StructuredExplanationOutput(
        summary="फास्टिंग ग्लूकोज 112 mg/dL है और स्थिति 'above_range' है।",
        parameters=[
            ParameterExplanation(
                parameter="Fasting Glucose",
                result="112",
                unit="mg/dL",
                reference_range="70 - 100",
                source_flag="High",
                status="above_range",
                what_it_measures="यह उपवास के बाद रक्त शर्करा मापता है।",
                simple_explanation="आपका 112 mg/dL मान 70 - 100 से 'above_range' है।",
                personalized_summary="112 mg/dL की स्थिति 'above_range' है।",
                medical_education_translation=MedicalEducationTranslation(
                    purpose="रक्त शर्करा की जाँच।",
                    why_tested="ऊर्जा और चयापचय जांचने के लिए।",
                    lower_levels="कम स्तर का संदर्भ।",
                    higher_levels="अधिक स्तर का संदर्भ।",
                    cannot_establish="यह अकेले निदान नहीं कर सकता।",
                ),
            )
        ],
        important_notes=[],
        missing_information=[],
        disclaimer="केवल शैक्षिक जानकारी।",
    )
    hi_clean, _ = _enrich_with_deterministic_xai(hi_raw, report, "hi")
    assert hi_clean.parameters[0].status == "above_range"
    assert "above_range" not in hi_clean.summary
    assert "above_range" not in hi_clean.parameters[0].simple_explanation
    assert "above_range" not in hi_clean.parameters[0].personalized_summary
    assert "निर्धारित सीमा से अधिक" in hi_clean.summary
    assert "'निर्धारित सीमा से अधिक'" not in hi_clean.summary
