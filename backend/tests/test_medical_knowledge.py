"""Synthetic tests for source-backed education and safe missing-evidence behavior."""

from app.services.medical_knowledge import (
    lookup_medical_education,
    with_report_context,
)
from app.schemas.explanation import (
    MedicalEducationTranslation,
    ParameterExplanation,
    StructuredExplanationOutput,
)
from app.schemas.report import ParameterRecord, ReportExtractionResponse
from app.services.ai_providers import (
    SYSTEM_PROMPT,
    build_sanitized_explanation_prompt,
)
from app.services.ai_validator import (
    ExplanationValidationError,
    _validate_specimen_context,
    validate_explanation_against_source,
)
from app.services.explanation_service import (
    _enrich_with_deterministic_xai,
    _validation_retry_guidance,
)
from app.services.xai_engine import (
    _group_for_parameter,
    lookup_educational_purpose,
)


def test_hba1c_thresholds_are_typed_and_cited():
    education = lookup_medical_education("HbA1c")

    assert education.verification_status == "verified"
    assert [item.value for item in education.thresholds] == [
        "<5.7",
        "5.7–6.4",
        ">=6.5",
    ]
    assert all(
        item.threshold_type == "diagnostic_criterion"
        and item.source_url.startswith("https://")
        and item.population_context
        and item.publication_or_update == "Last reviewed: 2018-04-20"
        for item in education.thresholds
    )


def test_hemoglobin_high_associations_and_source_date_are_cited():
    education = lookup_medical_education("Hemoglobin")

    assert education.possible_higher_associations
    assert all(
        association.sources
        and association.sources[0].publication_or_update == "Last updated: 2024-10-27"
        for association in education.possible_higher_associations
    )
    assert "sleep apnea" in education.higher_levels


def test_platelet_associations_cite_source_and_avoid_threshold_invention():
    education = lookup_medical_education("Platelet count")

    associations = (
        education.possible_lower_associations
        + education.possible_higher_associations
    )
    assert education.thresholds == []
    assert associations
    assert all(item.sources for item in associations)


def test_plural_platelet_label_resolves_its_own_education_and_measure():
    education = lookup_medical_education("Platelets")
    measure, _ = lookup_educational_purpose("Platelets")

    assert education.verification_status == "partially_verified"
    assert education.sources[0].url == (
        "https://medlineplus.gov/lab-tests/platelet-tests/"
    )
    assert education.thresholds == []
    assert "blood platelets" in measure.lower()


def test_cached_local_platelet_explanation_is_refreshed_from_its_analyte():
    source = ParameterRecord(
        parameter="Platelets",
        value="250",
        unit="x10^9/L",
        reference_range="150 - 450",
    )
    report = ReportExtractionResponse(
        success=True,
        filename="synthetic.docx",
        extracted_text="Synthetic laboratory report.",
        parameters=[source],
    )
    cached = StructuredExplanationOutput(
        summary="A synthetic platelet result is available.",
        parameters=[
            ParameterExplanation(
                parameter="Platelets",
                result="250",
                unit="x10^9/L",
                reference_range="150 - 450",
                status="within_range",
                what_it_measures="Reports the laboratory measurement for Platelets.",
                simple_explanation="The report lists a platelet result of 250.",
                educational_significance="Old generic local fallback text.",
            )
        ],
        disclaimer="Educational explanation only; not a diagnosis.",
    )

    enriched, _ = _enrich_with_deterministic_xai(
        cached, report, language="en", deterministic_fallback=True
    )
    result = enriched.parameters[0]

    assert "blood platelets" in result.what_it_measures.lower()
    assert result.medical_education.sources[0].url == (
        "https://medlineplus.gov/lab-tests/platelet-tests/"
    )


def test_common_analyte_mappings_keep_source_context_without_invented_thresholds():
    analytes = [
        "RBC",
        "HCT",
        "MCV",
        "Creatinine",
        "eGFR",
        "AST",
        "LDL",
        "HDL",
        "Triglycerides",
        "Glucose",
        "TSH",
        "Sodium",
        "Ferritin",
        "Serum Iron",
    ]

    for analyte in analytes:
        education = lookup_medical_education(analyte)

        assert education.verification_status == "partially_verified", analyte
        assert education.sources, analyte
        assert all(source.url.startswith("https://") for source in education.sources), analyte
        assert all(source.title and source.population_context for source in education.sources), analyte
        assert all(source.publication_or_update for source in education.sources), analyte
        assert education.thresholds == [], analyte

    wbc_education = lookup_medical_education("WBC", unit="x10^9/L")
    assert wbc_education.specimen_context == "blood"
    assert wbc_education.sources[0].url == (
        "https://medlineplus.gov/lab-tests/white-blood-count-wbc/"
    )


def test_differential_and_urine_mappings_are_cited_and_fail_closed_on_thresholds():
    cases = {
        "Blood differential": (
            "https://medlineplus.gov/lab-tests/blood-differential/",
            "Last updated: 2024-10-09",
        ),
        "Neutrophils": (
            "https://medlineplus.gov/lab-tests/blood-differential/",
            "Last updated: 2024-10-09",
        ),
        "Urinalysis": (
            "https://medlineplus.gov/urinalysis.html",
            "Last updated: 2024-10-09",
        ),
        "Blood, urine": (
            "https://medlineplus.gov/lab-tests/blood-in-urine/",
            "Last updated: 2024-10-31",
        ),
        "Protein, urine": (
            "https://medlineplus.gov/lab-tests/protein-in-urine/",
            "Last updated: 2024-12-02",
        ),
        "Nitrites, urine": (
            "https://medlineplus.gov/lab-tests/nitrites-in-urine/",
            "Last updated: 2024-11-05",
        ),
        "Bilirubin, urine": (
            "https://medlineplus.gov/lab-tests/bilirubin-in-urine/",
            "Last updated: 2024-12-02",
        ),
    }

    for analyte, (url, updated) in cases.items():
        education = lookup_medical_education(analyte)

        assert education.verification_status == "partially_verified", analyte
        assert education.sources and education.sources[0].url == url, analyte
        assert education.sources[0].publication_or_update == updated, analyte
        assert education.thresholds == [], analyte
        assert all(
            source.url.startswith("https://")
            and source.publication_or_update
            and source.population_context
            for association in (
                education.possible_lower_associations
                + education.possible_higher_associations
                + education.associated_symptoms
            )
            for source in association.sources
        ), analyte

    assert "could not be verified" in lookup_medical_education("Neutrophils").higher_levels
    assert "does not rule out" in lookup_medical_education("Nitrites, urine").lower_levels
    assert "persistently high" in lookup_medical_education("Protein, urine").higher_levels


def test_urine_ph_and_pus_cell_evidence_keep_measurement_context_and_sources():
    urine_ph = lookup_medical_education("Urine pH")
    assert [item.value for item in urine_ph.thresholds] == ["4.6-8.0"]
    assert urine_ph.thresholds[0].threshold_type == "reference_interval"
    assert urine_ph.thresholds[0].source_url == (
        "https://medlineplus.gov/ency/article/003583.htm"
    )
    assert "not a diagnostic criterion" in urine_ph.thresholds[0].population_context

    urine_cells = lookup_medical_education("WBC / pus cells")
    assert urine_cells.thresholds[0].value == ">5–8 leukocytes/HPF"
    assert urine_cells.thresholds[0].threshold_type == "other"
    assert "no agreed definition" in urine_cells.thresholds[0].population_context
    assert all(
        source.publication_or_update == "Published: 2016-02-26"
        for association in (
            urine_cells.possible_higher_associations
            + urine_cells.associated_symptoms
        )
        for source in association.sources
        if source.url == "https://pmc.ncbi.nlm.nih.gov/articles/PMC4758505/"
    )
    assert "cannot confirm" in urine_cells.cannot_establish


def test_urine_pus_cells_do_not_inherit_blood_wbc_description_or_group():
    urine_measure, urine_purpose = lookup_educational_purpose("Urine WBC")
    alias_measure, _ = lookup_educational_purpose("WBC / pus cells")
    blood_measure, _ = lookup_educational_purpose("WBC")

    assert "urine microscopy" in urine_measure.lower()
    assert "urinalysis" in urine_purpose.lower()
    assert alias_measure == urine_measure
    assert "white blood cells" in blood_measure.lower()
    assert "urinalysis" in _group_for_parameter("WBC / pus cells").lower()
    assert "white blood cell & differential" in _group_for_parameter("WBC").lower()


def test_urine_wbc_validator_requires_urine_context_and_rejects_blood_test_claims():
    import asyncio

    from app.services.ai_providers import LocalDeterministicProvider
    from app.services.ai_validator import validate_explanation_against_source

    source = ParameterRecord(
        parameter="WBC / pus cells",
        value="3-5",
        unit="/HPF",
        reference_range="0-5",
    )
    education = lookup_medical_education(source.parameter, unit=source.unit)
    assert education.specimen_context == "urine"
    report = ReportExtractionResponse(
        success=True,
        filename="synthetic-urine-report",
        extracted_text="WBC / pus cells: 3-5 /HPF (0-5)",
        parameters=[source],
        parameter_count=1,
    )
    prompt = build_sanitized_explanation_prompt(
        report, [source], language="gu"
    )
    assert '"specimen_context":"urine"' in prompt
    assert '"required_translation_item_counts":' in prompt
    assert '"unit":"/HPF"' in prompt
    assert "urine microscopy" in prompt.lower()
    assert "never describe a blood WBC count or CBC" in SYSTEM_PROMPT
    fallback = asyncio.run(
        LocalDeterministicProvider().generate_explanation(report, [source])
    )
    assert "urine microscopy" in (
        fallback.parameters[0].what_it_measures or ""
    ).lower()
    for language, urine_term in (
        ("hi", "मूत्र"),
        ("gu", "મૂત્ર"),
    ):
        provider = LocalDeterministicProvider()
        localized = asyncio.run(
            provider.generate_explanation(report, [source], language=language)
        )
        validated = validate_explanation_against_source(
            localized, [source], language=language
        )
        item = validated.parameters[0]
        assert urine_term in item.what_it_measures
        assert urine_term in item.medical_education_translation.purpose
        assert item.result == "3-5"
        assert item.unit == "/HPF"
        assert item.reference_range == "0-5"

    for language, urine_purpose, urine_measure, blood_claim in (
        (
            "hi",
            "यह जाँच मूत्र के नमूने में श्वेत रक्त कोशिकाएँ देखती है।",
            "यह जाँच मूत्र की सूक्ष्म जाँच में श्वेत रक्त कोशिकाएँ मापती है।",
            "यह परिणाम CBC blood count से जुड़ा है।",
        ),
        (
            "gu",
            "આ તપાસ મૂત્રના નમૂનામાં શ્વેત રક્તકણો જુએ છે.",
            "આ તપાસ મૂત્રની માઇક્રોસ્કોપિક તપાસમાં શ્વેત રક્તકણો માપે છે.",
            "આ પરિણામ CBC blood count સાથે જોડાયેલું છે.",
        ),
    ):
        translation = MedicalEducationTranslation(
            purpose=urine_purpose,
            why_tested=urine_purpose,
            lower_levels=urine_purpose,
            higher_levels=urine_purpose,
            cannot_establish=urine_purpose,
        )
        localized = ParameterExplanation(
            parameter=source.parameter,
            result=source.value,
            unit=source.unit,
            reference_range=source.reference_range,
            status="within_range",
            what_it_measures=urine_measure,
            simple_explanation=urine_purpose,
            medical_education_translation=translation,
        )
        _validate_specimen_context(localized, source, education, language)

        mixed = localized.model_copy(
            update={"simple_explanation": blood_claim}
        )
        try:
            _validate_specimen_context(mixed, source, education, language)
        except ExplanationValidationError as exc:
            assert "incorrectly describes a blood specimen" in str(exc)
        else:
            raise AssertionError(
                f"Blood-WBC description unexpectedly passed for {language}"
            )

    ambiguous_wbc = ParameterRecord(
        parameter="WBC",
        value="7.2",
        reference_range="4.0-11.0",
    )
    ambiguous_education = lookup_medical_education("WBC")
    assert ambiguous_education.specimen_context == "unknown"
    ambiguous_explanation = ParameterExplanation(
        parameter="WBC",
        result="7.2",
        reference_range="4.0-11.0",
        status="within_range",
        what_it_measures="Counts white blood cells.",
        simple_explanation="The reported count is within the printed interval.",
    )
    try:
        _validate_specimen_context(
            ambiguous_explanation,
            ambiguous_wbc,
            ambiguous_education,
            "en",
        )
    except ExplanationValidationError as exc:
        assert "could not be established" in str(exc)
    else:
        raise AssertionError("Ambiguous WBC specimen context unexpectedly passed")

    ambiguous_report = ReportExtractionResponse(
        success=True,
        filename="synthetic-ambiguous-wbc-report",
        extracted_text="WBC: 7.2 (4.0-11.0)",
        parameters=[ambiguous_wbc],
        parameter_count=1,
    )
    for language in ("en", "hi", "gu"):
        fallback_provider = LocalDeterministicProvider()
        fallback_output = asyncio.run(
            fallback_provider.generate_explanation(
                ambiguous_report, [ambiguous_wbc], language=language
            )
        )
        safe_fallback = validate_explanation_against_source(
            fallback_output, [ambiguous_wbc], language=language
        )
        safe_item = safe_fallback.parameters[0]
        assert "unknown" in safe_item.what_it_measures.lower() or (
            "अज्ञात" in safe_item.what_it_measures
            or "स्पष्ट नहीं" in safe_item.what_it_measures
            or "સ્પષ્ટ નથી" in safe_item.what_it_measures
        )
        assert lookup_medical_education("WBC").specimen_context == "unknown"


def test_retry_guidance_targets_translated_numbers_and_urine_specimen_mismatch():
    number_hint = _validation_retry_guidance(
        ExplanationValidationError(
        "Translated medical education for WBC introduced an unsupported number."
        ),
        "gu",
    )
    specimen_hint = _validation_retry_guidance(
        ExplanationValidationError(
        "Explanation for WBC / pus cells does not identify the urine specimen context."
        ),
        "gu",
    )

    assert "exact report value, unit, and reference interval" in number_hint
    assert "મૂત્ર" in specimen_hint
    assert "do not describe a blood count or CBC" in specimen_hint


def test_lipid_explanations_remain_analyte_specific():
    ldl = lookup_medical_education("LDL")
    hdl = lookup_medical_education("HDL")
    triglycerides = lookup_medical_education("Triglycerides")

    assert "LDL" in ldl.higher_levels
    assert "HDL" in hdl.higher_levels
    assert "triglycerides" in triglycerides.higher_levels
    assert len({ldl.higher_levels, hdl.higher_levels, triglycerides.higher_levels}) == 3
    assert all(
        education.possible_higher_associations[0].sources
        for education in (ldl, hdl, triglycerides)
    )


def test_transferrin_and_tibc_keep_verified_purpose_but_fail_closed_on_directions():
    for analyte in ("Transferrin", "TIBC"):
        education = lookup_medical_education(analyte)

        assert education.verification_status == "partially_verified"
        assert education.sources
        assert education.thresholds == []
        assert education.possible_lower_associations == []
        assert education.possible_higher_associations == []
        assert "could not be verified" in education.lower_levels
        assert "could not be verified" in education.higher_levels


def test_unknown_parameter_reports_unverified_context_without_claims():
    education = lookup_medical_education("Synthetic unusual analyte")

    assert education.verification_status == "unavailable"
    assert education.thresholds == []
    assert education.possible_lower_associations == []
    assert education.possible_higher_associations == []
    assert "could not be verified" in education.lower_levels


def test_personalized_summary_preserves_source_data_and_missing_interval():
    education = lookup_medical_education("Hemoglobin")
    summary = with_report_context(education, "10.4", "g/dL", None, "below_range")

    assert "10.4 g/dL" in summary
    assert "below range" in summary
    assert "does not list a reference interval" in summary


def test_personalized_summaries_cover_synthetic_result_states():
    education = lookup_medical_education("Hemoglobin")
    cases = [
        ("9", "g/dL", "12–16", "below_range", "9 g/dL", "12–16"),
        ("18", "g/dL", "12–16", "above_range", "18 g/dL", "12–16"),
        ("14", "g/dL", "12–16", "within_range", "14 g/dL", "12–16"),
        ("14", "g/dL", None, "range_unavailable", "14 g/dL", "does not list"),
        ("Negative", None, "Negative", "qualitative_reported", "Negative", "Negative"),
        (None, None, None, "missing_value", "not reported", "does not list"),
    ]

    for value, unit, reference, status, expected_value, expected_interval in cases:
        summary = with_report_context(education, value, unit, reference, status)
        assert expected_value in summary
        assert expected_interval in summary


def _translation_candidate(
    lower: str,
    personal: str,
    education_translation: MedicalEducationTranslation | None = None,
) -> StructuredExplanationOutput:
    return StructuredExplanationOutput(
        summary="Educational result summary.",
        parameters=[
            ParameterExplanation(
                parameter="HbA1c",
                result="6.8",
                unit="%",
                status="range_unavailable",
                what_it_measures="Measures average blood sugar over time.",
                simple_explanation="The report lists 6.8% with no printed range.",
                lower_level_explanation=lower,
                higher_level_explanation="Higher A1C categories include 5.7–6.4% and >=6.5%.",
                personalized_summary=personal,
                medical_education_translation=education_translation,
            )
        ],
        disclaimer="Educational information only; this is not a diagnosis.",
    )


def test_translation_keeps_numbers_from_verified_education_and_source():
    source = ParameterRecord(
        parameter="HbA1c",
        value="6.8",
        unit="%",
        reference_range=None,
    )
    candidate = _translation_candidate(
        "5.7%થી ઓછું સામાન્ય શ્રેણી છે.",
        "તમારો અહેવાલ 6.8% બતાવે છે; કોઈ રેન્જ નથી.",
    )

    validated = validate_explanation_against_source(candidate, [source])
    assert validated.parameters[0].personalized_summary == candidate.parameters[0].personalized_summary


def test_personalized_summary_allows_numbers_in_exact_report_unit():
    source = ParameterRecord(
        parameter="WBC",
        value="7.2",
        unit="10^9/L",
        reference_range="4.0 - 11.0",
    )
    education = lookup_medical_education(source.parameter, unit=source.unit)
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
        source_contexts=[
            "સ્રોતનો સંદર્ભ."
            for _ in education.sources
        ],
        cannot_establish=(
            "7.2 10^9/L પરિણામ અને 4.0 - 11.0 શ્રેણીથી એકલા "
            "કોઈ રોગનું નિદાન થતું નથી."
        ),
    )
    candidate = StructuredExplanationOutput(
        summary="અહેવાલમાં એક પરિણામ નોંધાયું છે.",
        parameters=[
            ParameterExplanation(
                parameter=source.parameter,
                result=source.value,
                unit=source.unit,
                reference_range=source.reference_range,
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
        disclaimer="Educational explanation only, not a diagnosis.",
    )

    validated = validate_explanation_against_source(
        candidate, [source], language="gu"
    )
    assert validated.parameters[0].personalized_summary == (
        candidate.parameters[0].personalized_summary
    )
    assert validated.disclaimer == (
        "આ માત્ર શૈક્ષણિક માહિતી છે; તે નિદાન કે સારવારની સલાહ નથી. "
        "તમારા પરિણામ અંગે યોગ્ય આરોગ્ય નિષ્ણાત સાથે ચર્ચા કરો."
    )

    hindi_phrase = "संभावित संबंध और संदर्भ।"
    hindi_translation = MedicalEducationTranslation(
        purpose="यह जाँच श्वेत रक्त कोशिकाओं की संख्या बताती है।",
        why_tested="रोग प्रतिरोधक क्षमता का मूल्यांकन करने के लिए यह जाँच की जाती है।",
        lower_levels="कम संख्या के कई संभावित कारण हो सकते हैं।",
        higher_levels="अधिक संख्या के कई संभावित कारण हो सकते हैं।",
        possible_lower_associations=[
            hindi_phrase for _ in education.possible_lower_associations
        ],
        possible_higher_associations=[
            hindi_phrase for _ in education.possible_higher_associations
        ],
        associated_symptoms=[
            hindi_phrase for _ in education.associated_symptoms
        ],
        influencing_factors=[
            hindi_phrase for _ in education.influencing_factors
        ],
        threshold_contexts=[hindi_phrase for _ in education.thresholds],
        source_contexts=[hindi_phrase for _ in education.sources],
        cannot_establish=(
            "7.2 10^9/L परिणाम और 4.0 - 11.0 सीमा से अकेले "
            "किसी बीमारी का निदान नहीं होता।"
        ),
    )
    hindi_candidate = candidate.model_copy(
        update={
            "summary": "रिपोर्ट में एक परिणाम दर्ज है।",
            "parameters": [
                candidate.parameters[0].model_copy(
                    update={
                        "what_it_measures": "यह जाँच श्वेत रक्त कोशिकाओं की संख्या मापती है।",
                        "simple_explanation": (
                            "आपका परिणाम 7.2 10^9/L है और यह रिपोर्ट की "
                            "4.0 - 11.0 सीमा में है।"
                        ),
                        "personalized_summary": (
                            "रिपोर्ट में 7.2 10^9/L परिणाम दर्ज है; "
                            "रिपोर्ट की सीमा 4.0 - 11.0 है।"
                        ),
                        "medical_education_translation": hindi_translation,
                    }
                )
            ],
            "disclaimer": "Educational explanation only, not a diagnosis.",
        }
    )
    hindi_validated = validate_explanation_against_source(
        hindi_candidate, [source], language="hi"
    )
    assert hindi_validated.disclaimer == (
        "यह केवल शैक्षिक जानकारी है; यह निदान या उपचार की सलाह नहीं है। "
        "अपने परिणामों पर योग्य स्वास्थ्यकर्मी से चर्चा करें।"
    )


def test_translation_rejects_invented_threshold():
    source = ParameterRecord(
        parameter="HbA1c",
        value="6.8",
        unit="%",
        reference_range=None,
    )
    candidate = _translation_candidate(
        "999%થી ઓછું સામાન્ય શ્રેણી છે.",
        "તમારો અહેવાલ 6.8% બતાવે છે.",
    )

    try:
        validate_explanation_against_source(candidate, [source])
    except ExplanationValidationError as exc:
        assert "unsupported number" in str(exc)
    else:
        raise AssertionError("Invented medical threshold should be rejected.")


def test_full_education_translation_preserves_verified_numbers_and_evidence_shape():
    source = ParameterRecord(
        parameter="HbA1c",
        value="6.8",
        unit="%",
        reference_range=None,
    )
    education = lookup_medical_education(source.parameter)
    education_translation = MedicalEducationTranslation(
        purpose="આ પરીક્ષણ હિમોગ્લોબિન સાથે જોડાયેલા ગ્લુકોઝને માપે છે.",
        why_tested="તે ડાયાબિટીસના મૂલ્યાંકન અને દેખરેખમાં મદદ કરે છે.",
        lower_levels="5.7%થી ઓછું સ્તર સામાન્ય શ્રેણી તરીકે વર્ણવાય છે.",
        higher_levels="5.7–6.4% પ્રીડાયાબિટીસ અને >=6.5% ડાયાબિટીસની શ્રેણી દર્શાવે છે.",
        possible_lower_associations=[
            "ઓછું સ્તર કેટલાક આરોગ્ય સંજોગો સાથે જોડાયેલું હોઈ શકે છે."
            for _ in education.possible_lower_associations
        ],
        possible_higher_associations=[
            "વધુ સ્તર કેટલાક આરોગ્ય સંજોગો સાથે જોડાયેલું હોઈ શકે છે."
            for _ in education.possible_higher_associations
        ],
        associated_symptoms=[
            "કેટલાક લક્ષણો સાથે સંબંધ હોઈ શકે છે."
            for _ in education.associated_symptoms
        ],
        influencing_factors=[
            "કેટલીક પરિસ્થિતિઓ પરિણામની ચોકસાઈને અસર કરી શકે છે."
            for _ in education.influencing_factors
        ],
        threshold_contexts=[
            "આ માપદંડની શ્રેણી અને લાગુ પડતો સંદર્ભ."
            for _ in education.thresholds
        ],
        source_contexts=[
            "સ્રોતનો સંબંધિત વિભાગ અને વસ્તી માટેનો સંદર્ભ."
            for _ in education.sources
        ],
        cannot_establish="એક પરિણામથી એકલું નિદાન થતું નથી અને પુષ્ટિ જરૂરી હોઈ શકે છે.",
    )
    candidate = _translation_candidate(
        "5.7%થી ઓછું સામાન્ય શ્રેણી છે.",
        "તમારો અહેવાલ 6.8% બતાવે છે; કોઈ રેન્જ નથી.",
        education_translation,
    )
    candidate_parameter = candidate.parameters[0].model_copy(
        update={
            "what_it_measures": "આ પરીક્ષણ સમયગાળા દરમિયાનના સરેરાશ ગ્લુકોઝને માપે છે.",
            "simple_explanation": "અહેવાલમાં 6.8% પરિણામ છે અને છાપેલી રેન્જ નથી.",
            "educational_significance": "આ માપ પરિણામને સમજવામાં મદદ કરે છે.",
            "higher_level_explanation": "5.7–6.4% અને >=6.5%ની શ્રેણીઓનો અલગ અર્થ છે.",
            "personalized_summary": "તમારા અહેવાલમાં 6.8% પરિણામ છે.",
        }
    )
    candidate = candidate.model_copy(
        update={
            "summary": "અહેવાલમાં આપેલા પરિણામોનું શૈક્ષણિક સારાંશ.",
            "parameters": [candidate_parameter],
            "disclaimer": "આ માહિતી શૈક્ષણિક છે, નિદાન કે સારવારની સલાહ નથી.",
        }
    )

    validated = validate_explanation_against_source(
        candidate, [source], language="gu"
    )

    assert (
        validated.parameters[0].medical_education_translation
        == education_translation
    )

    english_summary = candidate.model_copy(
        update={"summary": "Educational result summary."}
    )
    try:
        validate_explanation_against_source(
            english_summary, [source], language="gu"
        )
    except ExplanationValidationError as exc:
        assert "not sufficiently written in Gujarati native script" in str(exc)
    else:
        raise AssertionError("English summary must not pass Gujarati validation.")

    localized_digits = candidate.model_copy(
        update={"summary": "તમારું પરિણામ ૬.૮ છે."}
    )
    try:
        validate_explanation_against_source(
            localized_digits, [source], language="gu"
        )
    except ExplanationValidationError as exc:
        assert "ASCII numerals" in str(exc)
    else:
        raise AssertionError("Gujarati digits must not replace the source numerals.")

    translated_contexts = education_translation.model_copy(
        update={
            "threshold_contexts": [
                "999ની વસ્તી માટેનો સંદર્ભ."
                if index == 0
                else text
                for index, text in enumerate(
                    education_translation.threshold_contexts
                )
            ]
        }
    )
    invented_context_number = candidate.model_copy(
        update={
            "parameters": [
                candidate_parameter.model_copy(
                    update={
                        "medical_education_translation": translated_contexts
                    }
                )
            ]
        }
    )
    try:
        validate_explanation_against_source(
            invented_context_number, [source], language="gu"
        )
    except ExplanationValidationError as exc:
        assert "unsupported number" in str(exc)
    else:
        raise AssertionError("Translated source context must not invent numbers.")


def test_non_english_translation_requires_evidence_and_rejects_new_numbers():
    source = ParameterRecord(
        parameter="HbA1c",
        value="6.8",
        unit="%",
        reference_range=None,
    )
    education = lookup_medical_education(source.parameter)
    with_translation = MedicalEducationTranslation(
        purpose="માપ",
        why_tested="શા માટે",
        lower_levels="9%થી ઓછું સામાન્ય છે.",
        higher_levels="ઉચ્ચ સ્તર",
        influencing_factors=["પરિબળ"],
        threshold_contexts=[
            "માપદંડ અને સંદર્ભ." for _ in education.thresholds
        ],
        source_contexts=["સ્રોતનો સંદર્ભ." for _ in education.sources],
        cannot_establish="નિદાન નથી.",
    )
    candidate = _translation_candidate(
        "5.7%થી ઓછું સામાન્ય શ્રેણી છે.",
        "તમારો અહેવાલ 6.8% બતાવે છે.",
        with_translation,
    )

    try:
        validate_explanation_against_source(candidate, [source], language="hi")
    except ExplanationValidationError as exc:
        assert "unsupported number" in str(exc)
    else:
        raise AssertionError("Translated medical education must reject new numbers.")

    bad_shape = with_translation.model_copy(update={"influencing_factors": []})
    candidate_with_bad_shape = _translation_candidate(
        "5.7%થી ઓછું સામાન્ય શ્રેણી છે.",
        "તમારો અહેવાલ 6.8% બતાવે છે.",
        bad_shape,
    )
    try:
        validate_explanation_against_source(
            candidate_with_bad_shape, [source], language="gu"
        )
    except ExplanationValidationError as exc:
        assert "evidence item count" in str(exc)
    else:
        raise AssertionError("Translated lists must preserve source evidence counts.")

    without_translation = _translation_candidate(
        "5.7%થી ઓછું સામાન્ય શ્રેણી છે.",
        "તમારો અહેવાલ 6.8% બતાવે છે.",
    )
    try:
        validate_explanation_against_source(
            without_translation, [source], language="hi"
        )
    except ExplanationValidationError as exc:
        assert "is missing" in str(exc)
    else:
        raise AssertionError("Non-English response must include translated education.")


def test_non_english_xai_enrichment_does_not_reintroduce_english_fallbacks():
    source = ParameterRecord(
        parameter="HbA1c",
        value="6.8",
        unit="%",
        reference_range=None,
    )
    education = lookup_medical_education(source.parameter)
    translation = MedicalEducationTranslation(
        purpose="આ તપાસ સરેરાશ ગ્લુકોઝ માપે છે.",
        why_tested="આ તપાસ પરિણામ સમજવા માટે કરવામાં આવે છે.",
        lower_levels="ઓછા સ્તર માટે સંદર્ભ ઉપલબ્ધ નથી.",
        higher_levels="ઊંચા સ્તરના સંભવિત અર્થ વ્યક્તિ પ્રમાણે બદલાય છે.",
        possible_lower_associations=[
            "નીચા સ્તર સાથે સંકળાયેલ સંભાવના."
            for _ in education.possible_lower_associations
        ],
        possible_higher_associations=[
            "ઊંચા સ્તર સાથે સંકળાયેલ સંભાવના."
            for _ in education.possible_higher_associations
        ],
        associated_symptoms=[
            "સંભવિત રીતે જોડાયેલ લક્ષણ."
            for _ in education.associated_symptoms
        ],
        influencing_factors=[
            "પરિણામને પ્રભાવિત કરતું પરિબળ."
            for _ in education.influencing_factors
        ],
        threshold_contexts=[
            "માપદંડ અને લાગુ પડતો સંદર્ભ."
            for _ in education.thresholds
        ],
        source_contexts=[
            "સ્રોતનો સંબંધિત સંદર્ભ."
            for _ in education.sources
        ],
        cannot_establish="એક પરિણામથી એકલું નિદાન થતું નથી.",
    )
    candidate = _translation_candidate(
        "5.7%થી ઓછું સામાન્ય શ્રેણી છે.",
        "તમારા અહેવાલમાં 6.8% પરિણામ છે.",
        translation,
    )
    candidate_parameter = candidate.parameters[0].model_copy(
        update={
            "what_it_measures": "આ તપાસ સમયગાળા દરમિયાનનો સરેરાશ ગ્લુકોઝ માપે છે.",
            "simple_explanation": "અહેવાલમાં 6.8% પરિણામ છે અને છાપેલી રેન્જ નથી.",
            "educational_significance": "",
            "what_this_does_not_tell_us": "",
            "lower_level_explanation": "",
            "higher_level_explanation": "",
        }
    )
    candidate = candidate.model_copy(update={"parameters": [candidate_parameter]})
    report = ReportExtractionResponse(
        success=True,
        filename="synthetic.docx",
        extracted_text="Synthetic laboratory report.",
        parameters=[source],
    )

    enriched, _ = _enrich_with_deterministic_xai(
        candidate, report, language="gu"
    )
    result = enriched.parameters[0]

    assert result.what_this_does_not_tell_us == translation.cannot_establish
    assert result.educational_significance == translation.why_tested
    assert result.lower_level_explanation == translation.lower_levels
    assert result.higher_level_explanation == translation.higher_levels
    assert result.personalized_summary == "તમારા અહેવાલમાં 6.8% પરિણામ છે."


def test_ai_prompt_requests_full_translation_and_includes_unchanged_source_evidence():
    source = ParameterRecord(
        parameter="HbA1c",
        value="5.8",
        unit="%",
        reference_range=None,
    )
    report = ReportExtractionResponse(
        success=True,
        filename="synthetic.docx",
        extracted_text="Synthetic laboratory report.",
        parameters=[source],
    )

    for locale, language_name in (("hi", "Hindi"), ("gu", "Gujarati")):
        prompt = build_sanitized_explanation_prompt(report, [source], locale)

        assert f"natural {language_name}" in prompt
        assert "medical_education_translation" in prompt
        assert "https://www.niddk.nih.gov/health-information/diagnostic-tests/a1c-test" in prompt
        assert "Last reviewed: 2018-04-20" in prompt
        assert "5.7–6.4" in prompt
        assert "threshold_contexts" in prompt
        assert "source_contexts" in prompt
        assert "single-parameter request" in prompt
        assert "`missing_information` empty" in prompt
