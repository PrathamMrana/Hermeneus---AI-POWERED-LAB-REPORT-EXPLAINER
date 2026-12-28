"""Exhaustive coverage tests for every supported laboratory parameter profile across levels 1–3, en/hi/gu, low/normal/high, panels, and safety guards."""

import asyncio
from types import SimpleNamespace

import pytest

from app.schemas.report import ParameterRecord
from app.services.ai_providers import LocalDeterministicProvider
from app.services.ai_validator import (
    report_parameters_context,
    validate_explanation_against_source,
)
from app.services.explanation_depth import explain_unit
from app.services.explanation_profiles import BIOLOGY_PROFILES

_GENERIC_FILLER_PHRASES = (
    "this parameter is important for body functioning",
    "measures one substance or cell characteristic in your sample so doctors can compare",
)


def _synthetic_report(parameters: list[ParameterRecord], specimen: str = "EDTA blood and serum"):
    return SimpleNamespace(
        report_type="laboratory_parameters",
        metadata=SimpleNamespace(fields={"specimen": specimen}),
        parameters=parameters,
        narrative_findings=[],
        antibiotic_sensitivity_panels=[],
    )


def _generate_and_validate(
    parameters: list[ParameterRecord],
    target: ParameterRecord,
    language: str = "en",
    specimen: str = "EDTA blood and serum",
):
    report = _synthetic_report(parameters, specimen=specimen)
    provider = LocalDeterministicProvider()
    raw = asyncio.run(provider.generate_explanation(report, [target], language=language))
    with report_parameters_context(parameters):
        validated = validate_explanation_against_source(raw, [target], language)
    return validated.parameters[0]


# Representative uncommon + standard parameters covering every BIOLOGY_PROFILES entry.
_COVERAGE_CASES: list[tuple[str, str, str, str, str, str]] = [
    # (parameter, unit, ref_range, low_val, normal_val, high_val)
    ("MCHC", "g/dL", "32.0–36.0", "30.5", "34.0", "37.2"),
    ("RDW", "%", "11.5–14.5", "10.8", "13.0", "16.4"),
    ("ESR", "mm/hr", "0–20", "", "12", "38"),
    ("MPV", "fL", "7.5–11.5", "6.8", "9.5", "12.8"),
    ("PDW", "fL", "9.0–17.0", "8.2", "12.5", "18.5"),
    ("PCT (Plateletcrit)", "%", "0.10–0.28", "0.08", "0.20", "0.35"),
    ("Neutrophils", "%", "40–70", "32", "55", "78"),
    ("Lymphocytes", "%", "20–40", "14", "30", "48"),
    ("Monocytes", "%", "2–8", "1", "5", "12"),
    ("Eosinophils", "%", "1–6", "0", "3", "11"),
    ("Basophils", "%", "0–1", "", "0.5", "2.5"),
    ("HbA1c", "%", "4.0–5.6", "3.8", "5.2", "6.8"),
    ("Total Bilirubin", "mg/dL", "0.1–1.2", "", "0.7", "2.4"),
    ("Alkaline Phosphatase (ALP)", "U/L", "44–147", "30", "92", "195"),
    ("GGT", "U/L", "9–48", "6", "24", "82"),
    ("Albumin", "g/dL", "3.5–5.0", "2.9", "4.2", "5.4"),
    ("Globulin", "g/dL", "2.0–3.5", "1.6", "2.8", "4.1"),
    ("Total Protein", "g/dL", "6.0–8.3", "5.4", "7.1", "8.9"),
    ("A:G Ratio", "", "1.1–2.5", "0.8", "1.5", "2.9"),
    ("Uric Acid", "mg/dL", "3.5–7.2", "2.8", "5.4", "8.6"),
    ("Sodium", "mmol/L", "135–145", "129", "140", "150"),
    ("Potassium", "mEq/L", "3.5–5.0", "3.1", "4.2", "5.6"),
    ("Chloride", "mmol/L", "98–107", "93", "102", "112"),
    ("Bicarbonate", "mmol/L", "22–29", "18", "25", "32"),
    ("Calcium", "mg/dL", "8.5–10.5", "7.9", "9.4", "11.1"),
    ("Ferritin", "ng/mL", "30–300", "14", "120", "450"),
    ("Serum Iron", "µg/dL", "60–170", "40", "105", "210"),
    ("TIBC", "µg/dL", "240–450", "200", "330", "510"),
    ("Transferrin", "mg/dL", "200–360", "160", "270", "410"),
    ("C-Reactive Protein (CRP)", "mg/L", "0–5", "", "2.1", "18.5"),
    ("Vitamin D (25-OH)", "ng/mL", "30–100", "18", "45", "120"),
    ("Vitamin B12", "pg/mL", "200–900", "145", "480", "1100"),
    ("Folate", "ng/mL", "3.0–17.0", "2.1", "9.5", "21.0"),
    ("Prothrombin Time (PT)", "sec", "11.0–13.5", "9.8", "12.0", "16.2"),
    ("INR", "", "0.8–1.2", "0.7", "1.0", "2.1"),
    ("aPTT", "sec", "25–35", "22", "30", "44"),
    ("D-Dimer", "mg/L", "<0.5", "", "0.2", "1.3"),
    ("Fibrinogen", "mg/dL", "200–400", "150", "290", "480"),
    ("Urine Specific Gravity", "", "1.005–1.030", "1.002", "1.015", "1.035"),
    ("Urine pH", "", "4.5–8.0", "4.0", "6.0", "8.5"),
]


@pytest.mark.parametrize("param,unit,ref_range,low_val,normal_val,high_val", _COVERAGE_CASES)
def test_every_profile_low_normal_high_distinct_and_no_filler(
    param: str, unit: str, ref_range: str, low_val: str, normal_val: str, high_val: str
):
    scenarios = [("normal", normal_val), ("high", high_val)]
    if low_val:
        scenarios.append(("low", low_val))

    seen_l2: set[str] = set()
    for label, val in scenarios:
        flag = "LOW" if label == "low" else ("HIGH" if label == "high" else "")
        rec = ParameterRecord(
            parameter=param,
            value=val,
            unit=unit or None,
            reference_range=ref_range,
            result_flag=flag or None,
        )
        specimen = "urine" if "urine" in param.lower() else "EDTA blood and serum"
        exp = _generate_and_validate([rec], rec, language="en", specimen=specimen)

        # Zero generic filler text
        combined_lower = f"{exp.level_1_simple} {exp.level_2_report} {exp.level_3_scientific}".lower()
        for phrase in _GENERIC_FILLER_PHRASES:
            assert phrase not in combined_lower, f"Generic filler leaked for {param} ({label})"

        # All 3 levels must be populated and distinct
        assert exp.level_1_simple.strip()
        assert exp.level_2_report.strip()
        assert exp.level_3_scientific.strip()
        assert len({exp.level_1_simple, exp.level_2_report, exp.level_3_scientific}) == 3

        # Actual value must be anchored in Level 2
        assert val in exp.level_2_report, f"Exact value {val} missing in L2 for {param}"
        seen_l2.add(exp.level_2_report)

    assert len(seen_l2) == len(scenarios), f"L2 did not vary across quantities for {param}"


def test_every_biology_profile_matches_in_en_hi_gu():
    # Ensure every single BIOLOGY_PROFILES entry provides non-empty en/hi/gu keys
    required_keys = {"eli5", "lab_measure", "mechanism_low", "mechanism_high", "why_interval"}
    for pattern, localized in BIOLOGY_PROFILES:
        for lang in ("en", "hi", "gu"):
            assert lang in localized, f"Missing {lang} for {pattern.pattern}"
            assert required_keys.issubset(localized[lang].keys()), f"Missing keys in {lang} for {pattern.pattern}"
            for k in required_keys:
                assert localized[lang][k].strip(), f"Empty {k} in {lang} for {pattern.pattern}"


@pytest.mark.parametrize("language", ["en", "hi", "gu"])
def test_uncommon_analytes_multilingual_validation_passes(language: str):
    report_params = [
        ParameterRecord(parameter="RDW", value="15.8", unit="%", reference_range="11.5–14.5", result_flag="HIGH"),
        ParameterRecord(parameter="ESR", value="28", unit="mm/hr", reference_range="0–20", result_flag="HIGH"),
        ParameterRecord(parameter="HbA1c", value="6.1", unit="%", reference_range="4.0–5.6", result_flag="HIGH"),
        ParameterRecord(parameter="Vitamin D (25-OH)", value="18.5", unit="ng/mL", reference_range="30–100", result_flag="LOW"),
        ParameterRecord(parameter="Vitamin B12", value="240", unit="pg/mL", reference_range="200–900"),
        ParameterRecord(parameter="C-Reactive Protein (CRP)", value="12.4", unit="mg/L", reference_range="0–5", result_flag="HIGH"),
        ParameterRecord(parameter="Ferritin", value="22", unit="ng/mL", reference_range="30–300", result_flag="LOW"),
        ParameterRecord(parameter="INR", value="1.1", unit=None, reference_range="0.8–1.2"),
        ParameterRecord(parameter="Prothrombin Time (PT)", value="12.4", unit="sec", reference_range="11.0–13.5"),
        ParameterRecord(parameter="Sodium", value="138", unit="mmol/L", reference_range="135–145"),
        ParameterRecord(parameter="Potassium", value="4.2", unit="mEq/L", reference_range="3.5–5.0"),
        ParameterRecord(parameter="Uric Acid", value="7.9", unit="mg/dL", reference_range="3.5–7.2", result_flag="HIGH"),
    ]
    for target in report_params:
        exp = _generate_and_validate(report_params, target, language=language)
        assert exp.level_1_simple.strip()
        assert exp.level_2_report.strip()
        assert exp.level_3_scientific.strip()
        assert exp.unit_explanation.strip()


def test_new_panel_connections_synthesize_same_report_peers():
    coag = [
        ParameterRecord(parameter="Prothrombin Time (PT)", value="12.2", unit="sec", reference_range="11.0–13.5"),
        ParameterRecord(parameter="INR", value="1.05", unit=None, reference_range="0.8–1.2"),
        ParameterRecord(parameter="aPTT", value="29.0", unit="sec", reference_range="25–35"),
    ]
    exp_pt = _generate_and_validate(coag, coag[0], language="en")
    assert "INR: 1.05" in exp_pt.related_context_summary
    assert "aPTT: 29.0 sec" in exp_pt.related_context_summary
    assert "Coagulation Profile" in exp_pt.related_context_summary

    iron = [
        ParameterRecord(parameter="Ferritin", value="18", unit="ng/mL", reference_range="30–300", result_flag="LOW"),
        ParameterRecord(parameter="Serum Iron", value="45", unit="µg/dL", reference_range="60–170", result_flag="LOW"),
        ParameterRecord(parameter="TIBC", value="430", unit="µg/dL", reference_range="240–450"),
    ]
    exp_ferr = _generate_and_validate(iron, iron[0], language="en")
    assert "Serum Iron: 45 µg/dL" in exp_ferr.related_context_summary
    assert "TIBC: 430 µg/dL" in exp_ferr.related_context_summary
    assert "Iron Studies" in exp_ferr.related_context_summary

    inflamm = [
        ParameterRecord(parameter="C-Reactive Protein (CRP)", value="16.2", unit="mg/L", reference_range="0–5", result_flag="HIGH"),
        ParameterRecord(parameter="ESR", value="34", unit="mm/hr", reference_range="0–20", result_flag="HIGH"),
    ]
    exp_crp = _generate_and_validate(inflamm, inflamm[0], language="en")
    assert "ESR: 34 mm/hr" in exp_crp.related_context_summary
    assert "Inflammation Markers" in exp_crp.related_context_summary

    vitamins = [
        ParameterRecord(parameter="Vitamin D (25-OH)", value="19", unit="ng/mL", reference_range="30–100", result_flag="LOW"),
        ParameterRecord(parameter="Vitamin B12", value="310", unit="pg/mL", reference_range="200–900"),
        ParameterRecord(parameter="Folate", value="8.2", unit="ng/mL", reference_range="3.0–17.0"),
    ]
    exp_vit = _generate_and_validate(vitamins, vitamins[0], language="en")
    assert "Vitamin B12: 310 pg/mL" in exp_vit.related_context_summary
    assert "Folate: 8.2 ng/mL" in exp_vit.related_context_summary
    assert "Vitamins & Micronutrients" in exp_vit.related_context_summary


def test_extended_unit_decoders():
    for unit, expected_substr in [
        ("mg/L", "milligrams per liter"),
        ("g/L", "grams per liter"),
        ("mmol/L", "moles or milliequivalents per liter"),
        ("mEq/L", "moles or milliequivalents per liter"),
        ("µmol/L", "moles or milliequivalents per liter"),
        ("nmol/L", "moles or milliequivalents per liter"),
        ("pmol/L", "moles or milliequivalents per liter"),
        ("µg/dL", "micrograms per volume"),
        ("mm/hr", "millimeters per hour"),
        ("sec", "seconds"),
        ("mOsm/kg", "milliosmoles per kilogram"),
    ]:
        out = explain_unit(unit, "en")
        assert expected_substr in out.lower(), f"Unit {unit} decoder unexpected: {out}"


def test_wbc_unknown_specimen_remains_safely_withheld():
    wbc_unknown = ParameterRecord(
        parameter="WBC",
        value="8.4",
        unit=None,
        reference_range=None,
    )
    exp = _generate_and_validate([wbc_unknown], wbc_unknown, language="en", specimen="")
    combined = f"{exp.level_1_simple} {exp.level_2_report} {exp.level_3_scientific}".lower()
    assert "specimen" in combined and ("unknown" in combined or "withheld" in combined or "not specified" in combined)
