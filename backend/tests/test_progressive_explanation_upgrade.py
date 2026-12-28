"""Regression tests for the 3-level progressive AI explanation engine across quantities, units, related results, languages, cache, and safety."""

import asyncio
from types import SimpleNamespace

import pytest

from app.schemas.explanation import (
    MedicalEducationTranslation,
    ParameterExplanation,
    StructuredExplanationOutput,
)
from app.schemas.report import ParameterRecord
from app.services.ai_providers import LocalDeterministicProvider, ProviderCallError, TELEMETRY_REGISTRY
from app.services.ai_validator import (
    ExplanationValidationError,
    report_parameters_context,
    validate_explanation_against_source,
)
from app.services.explanation_service import generate_report_explanation
from app.services.medical_knowledge import lookup_medical_education
from tests.test_ai_explanation_engine import _StubProvider, _register_and_upload


def _synthetic_report(parameters: list[ParameterRecord]):
    return SimpleNamespace(
        report_type="laboratory_parameters",
        metadata=SimpleNamespace(fields={"specimen": "EDTA blood and serum"}),
        parameters=parameters,
        narrative_findings=[],
        antibiotic_sensitivity_panels=[],
    )


def _generate_deterministic(parameters: list[ParameterRecord], target_param: ParameterRecord, language: str = "en") -> ParameterExplanation:
    report = _synthetic_report(parameters)
    provider = LocalDeterministicProvider()
    raw = asyncio.run(provider.generate_explanation(report, [target_param], language=language))
    with report_parameters_context(parameters):
        validated = validate_explanation_against_source(raw, [target_param], language)
    return validated.parameters[0]


def test_hemoglobin_quantities_change_explanations_and_distances():
    cbc_peers = [
        ParameterRecord(parameter="RBC Count", value="4.65", unit="10^6/µL", reference_range="4.5–5.9"),
        ParameterRecord(parameter="Hematocrit (PCV)", value="40.2", unit="%", reference_range="40–50"),
        ParameterRecord(parameter="MCV", value="86.5", unit="fL", reference_range="80–100"),
        ParameterRecord(parameter="MCH", value="28.8", unit="pg", reference_range="27–33"),
    ]

    hb_134 = ParameterRecord(parameter="Hemoglobin", value="13.4", unit="g/dL", reference_range="13.0–17.0")
    hb_100 = ParameterRecord(parameter="Hemoglobin", value="10.0", unit="g/dL", reference_range="13.0–17.0", result_flag="LOW")
    hb_180 = ParameterRecord(parameter="Hemoglobin", value="18.0", unit="g/dL", reference_range="13.0–17.0", result_flag="HIGH")

    exp_134 = _generate_deterministic([hb_134, *cbc_peers], hb_134)
    exp_100 = _generate_deterministic([hb_100, *cbc_peers], hb_100)
    exp_180 = _generate_deterministic([hb_180, *cbc_peers], hb_180)

    assert "0.4 g/dL above the lower limit" in exp_134.level_2_report
    assert "3.6 g/dL below the upper limit" in exp_134.level_2_report
    assert "RBC Count: 4.65 10^6/µL" in exp_134.related_context_summary
    assert "Hematocrit (PCV): 40.2 %" in exp_134.related_context_summary
    assert "grams per deciliter" in exp_134.unit_explanation.lower()

    assert "3 g/dL" in exp_100.level_2_report
    assert "23.08%" in exp_100.level_2_report
    assert "+1 g/dL" in exp_180.level_2_report
    assert "5.88%" in exp_180.level_2_report
    assert "10.0 g/dL" in exp_100.level_2_report
    assert "18.0 g/dL" in exp_180.level_2_report

    # All three progressive levels must be distinct and non-repetitive, and vary by value
    for exp in (exp_134, exp_100, exp_180):
        assert len({exp.level_1_simple, exp.level_2_report, exp.level_3_scientific}) == 3
        assert exp.level_1_simple not in exp.level_2_report
        assert exp.level_2_report not in exp.level_3_scientific
    assert len({exp_134.level_2_report, exp_100.level_2_report, exp_180.level_2_report}) == 3


def test_glucose_quantities_and_lipids_one_sided_bounds():
    g95 = ParameterRecord(parameter="Fasting Blood Glucose", value="95", unit="mg/dL", reference_range="70–99")
    g106 = ParameterRecord(parameter="Fasting Blood Glucose", value="106", unit="mg/dL", reference_range="70–99", result_flag="HIGH")
    g150 = ParameterRecord(parameter="Fasting Blood Glucose", value="150", unit="mg/dL", reference_range="70–99", result_flag="HIGH")

    e95 = _generate_deterministic([g95], g95)
    e106 = _generate_deterministic([g106], g106)
    e150 = _generate_deterministic([g150], g150)

    assert "25 mg/dL above the lower limit" in e95.level_2_report
    assert "4 mg/dL below the upper limit" in e95.level_2_report
    assert "+7 mg/dL" in e106.level_2_report
    assert "7.07%" in e106.level_2_report
    assert "+51 mg/dL" in e150.level_2_report
    assert "51.52%" in e150.level_2_report

    ldl = ParameterRecord(parameter="LDL Cholesterol", value="121", unit="mg/dL", reference_range="<130")
    hdl = ParameterRecord(parameter="HDL Cholesterol", value="46", unit="mg/dL", reference_range=">=40")
    tot = ParameterRecord(parameter="Total Cholesterol", value="196", unit="mg/dL", reference_range="<200")
    trig = ParameterRecord(parameter="Triglycerides", value="145", unit="mg/dL", reference_range="<150")
    lipid_panel = [tot, hdl, ldl, trig]

    e_ldl = _generate_deterministic(lipid_panel, ldl)
    e_hdl = _generate_deterministic(lipid_panel, hdl)

    assert "margin of 9 mg/dL below 130 mg/dL" in e_ldl.level_2_report
    assert "0.00%" not in e_ldl.level_2_report
    assert "HDL Cholesterol: 46 mg/dL" in e_ldl.related_context_summary
    assert "margin of 6 mg/dL above 40 mg/dL" in e_hdl.level_2_report
    assert "0.00%" not in e_hdl.level_2_report


def test_multilingual_progressive_fallback_caching_and_safety():
    _, user, rep = _register_and_upload(f"prog_e2e_{id(object())}@synthetic.test")
    rid = rep["report_id"]

    async def fail_ai(_r, _p):
        raise ProviderCallError("timeout", "Provider unavailable", retryable=False)

    TELEMETRY_REGISTRY.reset()
    failing = _StubProvider("sarvam", "sarvam-105b", fail_ai)
    local = LocalDeterministicProvider()

    for lang in ("en", "hi", "gu"):
        fresh = asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=rid,
                language=lang,
                regenerate=True,
                providers_override=[failing, local],
            )
        )
        assert fresh.cached is False
        assert fresh.is_deterministic_fallback is True
        hb = fresh.explanation.parameters[0]
        assert hb.unit_explanation
        assert hb.level_1_simple
        assert hb.level_2_report
        assert hb.level_3_scientific

        cached = asyncio.run(
            generate_report_explanation(
                user_id=user["id"],
                report_id=rid,
                language=lang,
                regenerate=False,
                providers_override=[failing, local],
            )
        )
        assert cached.cached is True
        assert cached.explanation.parameters[0].level_2_report == hb.level_2_report


def test_validator_allows_calculated_margins_but_blocks_invented_thresholds_and_diagnosis():
    hb = ParameterRecord(parameter="Hemoglobin", value="13.4", unit="g/dL", reference_range="13.0–17.0")
    rbc = ParameterRecord(parameter="RBC Count", value="4.65", unit="10^6/µL", reference_range="4.5–5.9")
    edu = lookup_medical_education("Hemoglobin")
    ok_payload = StructuredExplanationOutput(
        summary="Educational overview for Hemoglobin.",
        parameters=[
            ParameterExplanation(
                parameter="Hemoglobin",
                result="13.4",
                unit="g/dL",
                reference_range="13.0–17.0",
                status="within_range",
                what_it_measures="Measures hemoglobin protein carrying oxygen in red blood cells.",
                simple_explanation="Hemoglobin is 13.4 g/dL, within 13.0–17.0 g/dL.",
                personalized_summary="13.4 g/dL sits 0.4 g/dL above 13.0 and 3.6 g/dL below 17.0.",
                level_1_simple="Oxygen delivery trucks inside red blood cells.",
                level_2_report="13.4 g/dL is 0.4 g/dL above 13.0 and 3.6 g/dL below 17.0 alongside RBC Count 4.65 10^6/µL.",
                level_3_scientific="Bone marrow synthesis and oxygen unloading physiology.",
                related_context_summary="RBC Count is 4.65 10^6/µL within 4.5–5.9.",
                medical_education=edu,
            )
        ],
        disclaimer="Educational only, not a diagnosis.",
    )
    with report_parameters_context([hb, rbc]):
        validated = validate_explanation_against_source(ok_payload, [hb], "en")
    assert "0.4 g/dL" in validated.parameters[0].level_2_report

    # Fabricated number inside level_2_report must still be rejected
    bad_num = ok_payload.model_copy(
        update={
            "parameters": [
                ok_payload.parameters[0].model_copy(
                    update={"level_2_report": "Hemoglobin 13.4 g/dL requires target 19.5 g/dL."}
                )
            ]
        }
    )
    with pytest.raises(ExplanationValidationError):
        with report_parameters_context([hb, rbc]):
            validate_explanation_against_source(bad_num, [hb], "en")

    # Diagnostic phrasing inside level_1_simple / level_3_scientific must be rejected
    bad_diag = ok_payload.model_copy(
        update={
            "parameters": [
                ok_payload.parameters[0].model_copy(
                    update={"level_3_scientific": "Confirms that you have anemia."}
                )
            ]
        }
    )
    with pytest.raises(ExplanationValidationError):
        with report_parameters_context([hb, rbc]):
            validate_explanation_against_source(bad_diag, [hb], "en")


def test_full_18_param_deterministic_fallback_and_prompt_key_sanitization():
    from app.services.explanation_service import _humanize_status_tokens
    from tests.test_multiformat_upload import _EIGHTEEN_PANELS

    params = [
        ParameterRecord(
            parameter=r[0],
            value=r[1],
            unit=r[2],
            reference_range=r[3],
            result_flag=r[4],
        )
        for _, rows in _EIGHTEEN_PANELS
        for r in rows
    ]
    report = _synthetic_report(params)
    local = LocalDeterministicProvider()
    for lang in ("en", "hi", "gu"):
        out = asyncio.run(local.generate_explanation(report, params, language=lang))
        with report_parameters_context(params):
            validated = validate_explanation_against_source(out, params, lang)
        assert len(validated.parameters) == 18
        assert all(p.level_2_report for p in validated.parameters)
        assert all(p.unit_explanation for p in validated.parameters)

    sanitized = _humanize_status_tokens(
        "Because no other parameters are listed in related_in_report_details, it stands alone.",
        "en",
    )
    assert "related_in_report_details" not in sanitized
    assert "the same-report panel context" in sanitized
