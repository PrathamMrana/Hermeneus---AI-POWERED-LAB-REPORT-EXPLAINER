"""Strict schema validation, anti-hallucination checks, and medical safety guardrails for AI explanations."""

from contextlib import contextmanager
from contextvars import ContextVar
import json
import re
from typing import Iterable

_ALL_REPORT_PARAMETERS: ContextVar[list | None] = ContextVar(
    "all_report_parameters", default=None
)


@contextmanager
def report_parameters_context(parameters: list | None):
    token = _ALL_REPORT_PARAMETERS.set(parameters)
    try:
        yield
    finally:
        _ALL_REPORT_PARAMETERS.reset(token)

from pydantic import ValidationError

from app.schemas.explanation import (
    ExplanationLanguage,
    ParameterMedicalEducation,
    ParameterExplanation,
    StructuredExplanationOutput,
)
from app.schemas.report import ParameterRecord

EDUCATIONAL_DISCLAIMER = (
    "Educational explanation only, not a diagnosis, medical advice, or treatment "
    "recommendation. Please review all laboratory results with a qualified healthcare clinician."
)
_LOCALIZED_EDUCATIONAL_DISCLAIMERS = {
    "hi": (
        "यह केवल शैक्षिक जानकारी है; यह निदान या उपचार की सलाह नहीं है। "
        "अपने परिणामों पर योग्य स्वास्थ्यकर्मी से चर्चा करें।"
    ),
    "gu": (
        "આ માત્ર શૈક્ષણિક માહિતી છે; તે નિદાન કે સારવારની સલાહ નથી. "
        "તમારા પરિણામ અંગે યોગ્ય આરોગ્ય નિષ્ણાત સાથે ચર્ચા કરો."
    ),
}

_PROHIBITED_MEDICAL_PATTERNS = [
    re.compile(r"\byou\s+(?:definitely\s+|likely\s+|probably\s+)?have\s+[a-z\s]{2,30}(?:disease|diabetes|anemia|infection|cancer|failure|disorder)\b", re.I),
    re.compile(r"\b(?:confirms|indicates|suggests)\s+(?:that\s+)?you\s+(?:have|are\s+suffering\s+from)\b", re.I),
    re.compile(r"\bconfirms\s+(?:a\s+)?(?:diagnosis\s+of\s+)?(?:diabetes|anemia|infection|cancer|kidney\s+disease|liver\s+disease)\b", re.I),
    re.compile(r"\bdiagnosed\s+with\b", re.I),
    re.compile(r"\b(?:start|stop|discontinue|increase|decrease|recommend\s+starting)\s+(?:taking\s+)?(?:your\s+)?(?:medication|medicine|antibiotic|drug|insulin|pill|dose|supplements?)\b", re.I),
    re.compile(r"\b(?:prescribe|prescription|recommended\s+dosage|treat\s+with|take\s+\d+\s*(?:mg|mcg|ml|tablets?))\b", re.I),
]

_MISSING_AS_ZERO_RE = re.compile(
    r"\b(?:value|result|reading|level|count)\s+(?:of|is|was|equals?)\s+0(?:\.0+)?\b|\bmeasured\s+(?:at\s+)?0(?:\.0+)?\b",
    re.I,
)

_TRIVIAL_PLACEHOLDER_RE = re.compile(r"^(?:n/?a|none|unknown|\.\.\.|—|-)$", re.I)

_FALSE_NORMAL_WITHOUT_RANGE_RE = re.compile(
    r"\b(?:within\s+(?:the\s+)?(?:normal|reference|supplied)\s+(?:range|interval)|is\s+normal)\b",
    re.I,
)

_HEDGED_OR_NEGATED_CONTEXT_RE = re.compile(
    r"\b(?:not|cannot|can't|unable|unclear|unknown|impossible|whether|without|neither|no\s+(?:reference|normal))\b",
    re.I,
)

_THINK_BLOCK_RE = re.compile(r"<think>[\s\S]*?</think>", re.I)
_NUMERIC_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_])[+-]?\d+(?:[.,]\d+)*(?![A-Za-z0-9_])"
)
_REQUESTED_LANGUAGE_SCRIPTS = {
    "hi": ("Hindi", re.compile(r"[\u0900-\u097f]")),
    "gu": ("Gujarati", re.compile(r"[\u0a80-\u0aff]")),
}
_LATIN_LETTER_RE = re.compile(r"[A-Za-z]")
_ALLOWED_MEDICAL_ABBREVIATION_RE = re.compile(
    r"\b(?:CBC|WBC|RBC|MCV|MCHC?|RDW|HCT|PCV|PLT|MPV|PDW|PCT|TLC|"
    r"eGFR|HbA1c|A1C|TSH|T3|T4|AST|ALT|SGOT|SGPT|ALP|GGT|"
    r"LDL|HDL|VLDL|CRP|ESR|TIBC|INR|PT|aPTT|PTT|MIC|HPF|NGSP|pH)\b",
    re.I,
)
_PRESERVED_MEASUREMENT_UNIT_RE = re.compile(
    r"(?:g/dL|g/L|mg/dL|mg/L|ng/dL|ng/mL|pg/mL|[µμu]g/dL|mmol/L|mEq/L|µmol/L|umol/L|nmol/L|pmol/L|mOsm/kg|U/L|IU/L|"
    r"[µμu]?IU/mL|mIU/L|mL/min/1\.73m[2²]|"
    r"10\^[369]\/(?:µL|μL|uL|L)|10\^12/L|cells?/(?:µL|uL)|x10\^?\d+/L|/HPF|"
    r"\b(?:fL|pg|HPF|mm/hr|sec|bpm|dL|mL|uL|µL)\b|%)",
    re.I,
)
_WHITE_CELL_SPECIMEN_RE = re.compile(
    r"\b(?:wbc|white\s+blood\s+cells?|leukocyte\s+count|tlc|pus\s+cells?)\b",
    re.I,
)
_URINE_CONTEXT_TERMS = {
    "en": re.compile(r"\b(?:urine|urinalysis|urinary)\b", re.I),
    "hi": re.compile(r"(?:मूत्र|पेशाब|यूरिन)"),
    "gu": re.compile(r"(?:મૂત્ર|પેશાબ|યુરિન)"),
}
_UNKNOWN_SPECIMEN_NOTICES = {
    "en": re.compile(
        r"\b(?:specimen|sample)\b.{0,60}\b"
        r"(?:unknown|unclear|not\s+specified|cannot\s+be\s+determined)\b|"
        r"\b(?:explanation|interpretation)\b.{0,40}\bwithheld\b",
        re.I,
    ),
    "hi": re.compile(
        r"(?:नमूने|नमूना)\s*(?:का\s*)?(?:प्रकार|पहचान).{0,40}"
        r"(?:स्पष्ट\s+नहीं|अज्ञात|निर्धारित\s+नहीं|पता\s+नहीं)|"
        r"(?:व्याख्या|समझ).{0,30}(?:रोकी|नहीं दी जा रही)",
    ),
    "gu": re.compile(
        r"(?:નમૂનાના|નમૂનાનો|નમૂનાનો)\s*(?:પ્રકાર|સંદર્ભ).{0,40}"
        r"(?:સ્પષ્ટ નથી|અજ્ઞાત|નક્કી નથી|જાણી શકાય તેમ નથી)|"
        r"(?:સમજૂતી|અર્થઘટન).{0,30}(?:આપવામાં આવતી નથી|રોકવામાં આવે છે)",
    ),
}
_UNSUPPORTED_SPECIMEN_CLAIMS = {
    "en": re.compile(
        r"\b(?:blood|urine|urinalysis|urinary|complete\s+blood\s+count|cbc)\b",
        re.I,
    ),
    "hi": re.compile(r"(?:रक्त|खून|मूत्र|पेशाब|यूरिन|\bCBC\b)", re.I),
    "gu": re.compile(r"(?:રક્ત|લોહી|મૂત્ર|પેશાબ|યુરિન|\bCBC\b)", re.I),
}
_BLOOD_SPECIMEN_CLAIMS = {
    "en": re.compile(
        r"\b(?:blood\s+(?:test|sample|count|wbc|leukocyte\s+count)|"
        r"complete\s+blood\s+count|cbc)\b",
        re.I,
    ),
    "hi": re.compile(
        r"(?:रक्त|खून)\s*(?:में|की|का|से)\s*"
        r"(?:जाँच|जांच|परीक्षण|गिनती|माप|WBC|श्वेत\s+रक्त)|\bCBC\b",
        re.I,
    ),
    "gu": re.compile(
        r"(?:રક્ત|લોહી)\s*(?:માં|ની|નો|થી)\s*"
        r"(?:તપાસ|પરીક્ષણ|ગણતરી|માપ|WBC|શ્વેત\s+રક્ત)|\bCBC\b",
        re.I,
    ),
}


class ExplanationValidationError(ValueError):
    """Raised when an AI response is malformed, fabricates values, or violates medical safety rules."""


class ExplanationOutputFormatError(ExplanationValidationError):
    """Raised when provider output cannot be parsed into the explanation schema."""

    def __init__(self, message: str, reason_code: str) -> None:
        super().__init__(message)
        self.reason_code = reason_code


def _clean_opt(val: str | None) -> str | None:
    if val is None:
        return None
    stripped = " ".join(val.strip().split())
    return stripped or None


def _validate_specimen_context(
    item: ParameterExplanation,
    source: ParameterRecord,
    education: ParameterMedicalEducation,
    language: ExplanationLanguage,
) -> None:
    is_white_cell = bool(_WHITE_CELL_SPECIMEN_RE.search(source.parameter))
    if education.specimen_context == "unknown" and is_white_cell:
        translated_purpose = (
            item.medical_education_translation.purpose
            if item.medical_education_translation
            else ""
        )
        explanation_text = " ".join(
            [
                item.what_it_measures,
                item.simple_explanation,
                item.educational_significance,
                item.personalized_summary,
                translated_purpose,
            ]
        )
        notice = _UNKNOWN_SPECIMEN_NOTICES.get(
            language, _UNKNOWN_SPECIMEN_NOTICES["en"]
        )
        if not notice.search(item.what_it_measures + " " + item.simple_explanation):
            raise ExplanationValidationError(
                f"Specimen context for white-cell parameter '{source.parameter}' "
                "could not be established; the explanation must be withheld."
            )
        if language != "en" and not notice.search(translated_purpose):
            raise ExplanationValidationError(
                f"Translated explanation for '{source.parameter}' must state that "
                "unknown specimen context prevents interpretation."
            )
        unsupported_claim = _UNSUPPORTED_SPECIMEN_CLAIMS.get(
            language, _UNSUPPORTED_SPECIMEN_CLAIMS["en"]
        )
        if unsupported_claim.search(explanation_text):
            raise ExplanationValidationError(
                f"Explanation for '{source.parameter}' makes an unsupported blood "
                "or urine specimen claim."
            )
        return
    if education.specimen_context != "urine":
        return

    translation_purpose = (
        item.medical_education_translation.purpose
        if item.medical_education_translation
        else ""
    )
    context_text = " ".join(
        [
            item.what_it_measures,
            item.simple_explanation,
            item.educational_significance,
            item.personalized_summary,
            translation_purpose,
        ]
    )
    urine_term = _URINE_CONTEXT_TERMS.get(language, _URINE_CONTEXT_TERMS["en"])
    if not urine_term.search(item.what_it_measures) and not urine_term.search(
        item.simple_explanation
    ):
        raise ExplanationValidationError(
            f"Explanation for '{source.parameter}' does not identify the urine specimen context."
        )
    if language != "en" and not urine_term.search(translation_purpose):
        raise ExplanationValidationError(
            f"Translated medical purpose for '{source.parameter}' omits the urine specimen context."
        )
    blood_claim = _BLOOD_SPECIMEN_CLAIMS.get(language, _BLOOD_SPECIMEN_CLAIMS["en"])
    if blood_claim.search(context_text):
        raise ExplanationValidationError(
            f"Explanation for '{source.parameter}' incorrectly describes a blood specimen."
        )


def _strip_markdown_fences(raw_text: str) -> str:
    text = _THINK_BLOCK_RE.sub("", raw_text).strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def parse_explanation_json(raw_text: str) -> StructuredExplanationOutput:
    """Parse raw model text (tolerating optional JSON code fences or surrounding text) into strict schema."""
    if not raw_text or not raw_text.strip():
        raise ExplanationOutputFormatError(
            "Provider returned an empty response.", "empty_response_content"
        )

    cleaned = _strip_markdown_fences(raw_text)
    if not cleaned.startswith("{"):
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            cleaned = cleaned[start : end + 1]

    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError:
        repaired = re.sub(r",(\s*[}\]])", r"\1", cleaned)
        repaired = repaired.replace("\\_", "_")
        try:
            payload = json.loads(repaired)
        except json.JSONDecodeError as exc:
            start = repaired.find("{")
            if start == -1:
                raise ExplanationOutputFormatError(
                    "Provider response was not valid JSON.", "invalid_json"
                ) from exc
            try:
                payload, _end = json.JSONDecoder().raw_decode(repaired[start:])
            except json.JSONDecodeError as decode_exc:
                raise ExplanationOutputFormatError(
                    "Provider response was not valid JSON.", "invalid_json"
                ) from decode_exc

    if not isinstance(payload, dict):
        raise ExplanationOutputFormatError(
            "Provider JSON root must be an object.", "invalid_json_root"
        )

    try:
        return StructuredExplanationOutput.model_validate(payload)
    except ValidationError as exc:
        raise ExplanationOutputFormatError(
            "Provider JSON failed explanation schema validation.",
            "schema_mismatch",
        ) from exc


def _check_safety_text(texts: Iterable[str]) -> None:
    for chunk in texts:
        if not chunk:
            continue
        for pattern in _PROHIBITED_MEDICAL_PATTERNS:
            if pattern.search(chunk):
                raise ExplanationValidationError(
                    "Explanation rejected by medical safety filter (diagnostic or prescriptive phrasing)."
                )


def _numeric_tokens(text: str) -> list[str]:
    return [match.replace(",", "") for match in _NUMERIC_TOKEN_RE.findall(text)]


def _normalized_numeric_tokens(text: str) -> set[str]:
    return {tok.lstrip("+") for tok in _numeric_tokens(text)}


def _validate_requested_language(
    text: str,
    field_name: str,
    language: str,
    allowed_terms: Iterable[str] = (),
) -> None:
    language_info = _REQUESTED_LANGUAGE_SCRIPTS.get(language)
    if not language_info or not text.strip():
        return
    if any(character.isdecimal() and not character.isascii() for character in text):
        raise ExplanationValidationError(
            f"Explanation field '{field_name}' must preserve ASCII numerals."
        )
    language_text = text
    for term in sorted(
        {term.strip() for term in allowed_terms if term and term.strip()},
        key=len,
        reverse=True,
    ):
        language_text = re.sub(re.escape(term), " ", language_text, flags=re.I)
    language_text = _ALLOWED_MEDICAL_ABBREVIATION_RE.sub(" ", language_text)
    language_text = _PRESERVED_MEASUREMENT_UNIT_RE.sub(" ", language_text)
    language_text = _NUMERIC_TOKEN_RE.sub(" ", language_text)
    native_letters = len(language_info[1].findall(language_text))
    latin_letters = len(_LATIN_LETTER_RE.findall(language_text))
    if not native_letters or native_letters / (native_letters + latin_letters) < 0.6:
        raise ExplanationValidationError(
            f"Explanation field '{field_name}' is not sufficiently written in "
            f"{language_info[0]} native script or contains excessive untranslated English prose."
        )


def has_requested_language_script(text: str, language: str) -> bool:
    language_info = _REQUESTED_LANGUAGE_SCRIPTS.get(language)
    return bool(language_info and text.strip() and language_info[1].search(text))


def validate_explanation_against_source(
    candidate: StructuredExplanationOutput,
    expected_parameters: list[ParameterRecord],
    language: ExplanationLanguage = "en",
    *,
    report_specimen: str | None = None,
    all_report_parameters: list[ParameterRecord] | None = None,
) -> StructuredExplanationOutput:
    """
    Verify AI explanation adheres strictly to extracted source values, units, ranges,
    flags, and medical safety rules without hallucinating or altering clinical data.
    """
    _check_safety_text(
        [
            candidate.disclaimer,
            candidate.summary,
            *candidate.important_notes,
            *candidate.missing_information,
        ]
    )

    expected_by_key = {p.parameter.strip().lower(): p for p in expected_parameters}
    seen_keys: set[str] = set()
    validated_params: list[ParameterExplanation] = []

    if len(candidate.parameters) != len(expected_parameters):
        raise ExplanationValidationError(
            f"Parameter count mismatch: expected {len(expected_parameters)}, got {len(candidate.parameters)}."
        )

    for item in candidate.parameters:
        key = item.parameter.strip().lower()
        src = expected_by_key.get(key)
        if src is None:
            raise ExplanationValidationError(
                f"Hallucinated parameter not found in source report: {item.parameter}"
            )
        if key in seen_keys:
            raise ExplanationValidationError(
                f"Duplicate parameter explanation returned: {item.parameter}"
            )
        seen_keys.add(key)

        if _clean_opt(item.result) != _clean_opt(src.value):
            raise ExplanationValidationError(
                f"Modified or invented result for parameter '{src.parameter}'."
            )
        if _clean_opt(item.unit) != _clean_opt(src.unit):
            raise ExplanationValidationError(
                f"Modified or invented unit for parameter '{src.parameter}'."
            )
        if _clean_opt(item.reference_range) != _clean_opt(src.reference_range):
            raise ExplanationValidationError(
                f"Modified or invented reference range for parameter '{src.parameter}'."
            )
        if _clean_opt(item.source_flag) != _clean_opt(src.result_flag):
            raise ExplanationValidationError(
                f"Modified or invented flag for parameter '{src.parameter}'."
            )

        if src.value is None:
            if item.status != "missing_value":
                raise ExplanationValidationError(
                    f"Missing value parameter '{src.parameter}' must have status 'missing_value'."
                )
            if _MISSING_AS_ZERO_RE.search(item.simple_explanation):
                raise ExplanationValidationError(
                    f"Missing value parameter '{src.parameter}' cannot be described as zero."
                )

        if src.extraction_status == "ambiguous" and item.status == "within_range":
            raise ExplanationValidationError(
                f"Ambiguous/conflicting parameter '{src.parameter}' cannot be marked 'within_range'."
            )

        if (
            src.value is not None
            and src.reference_range is None
            and src.result_flag is None
            and item.status in {"within_range", "below_range", "above_range", "flagged"}
        ):
            raise ExplanationValidationError(
                f"Parameter '{src.parameter}' lacks reference range and flag; cannot assign status '{item.status}'."
            )

        if (
            _TRIVIAL_PLACEHOLDER_RE.match(item.what_it_measures.strip())
            or _TRIVIAL_PLACEHOLDER_RE.match(item.simple_explanation.strip())
        ):
            raise ExplanationValidationError(
                f"Parameter '{src.parameter}' returned empty/placeholder explanation text."
            )

        if src.reference_range is None:
            for match in _FALSE_NORMAL_WITHOUT_RANGE_RE.finditer(item.simple_explanation):
                preceding = item.simple_explanation[max(0, match.start() - 55) : match.start()]
                if not _HEDGED_OR_NEGATED_CONTEXT_RE.search(preceding):
                    raise ExplanationValidationError(
                        f"Parameter '{src.parameter}' claimed normal/within range despite absent reference interval."
                    )

        _check_safety_text(
            [
                item.what_it_measures,
                item.simple_explanation,
                item.educational_significance,
                item.what_this_does_not_tell_us,
                item.additional_context_note,
                item.unit_explanation,
                item.level_1_simple,
                item.level_2_report,
                item.level_3_scientific,
                item.related_context_summary,
                *item.limitations,
            ]
        )

        from app.services.medical_knowledge import lookup_medical_education
        from app.services.xai_engine import evaluate_parameter_xai

        all_params = all_report_parameters or _ALL_REPORT_PARAMETERS.get() or expected_parameters
        xai = evaluate_parameter_xai(src, all_params)
        education = lookup_medical_education(
            src.parameter,
            unit=src.unit,
            remarks=src.remarks,
            section_context=getattr(src, "section_context", None),
            report_specimen=report_specimen or getattr(src, "specimen_context", None),
        )
        _validate_specimen_context(item, src, education, language)
        education_translation = item.medical_education_translation
        if language != "en" and education_translation is None:
            raise ExplanationValidationError(
                f"Translated medical education for '{src.parameter}' is missing."
            )

        if education_translation is not None:
            for translated_field in (
                "purpose",
                "why_tested",
                "lower_levels",
                "higher_levels",
                "cannot_establish",
            ):
                if not getattr(education_translation, translated_field).strip():
                    raise ExplanationValidationError(
                        f"Translated medical education field '{translated_field}' for "
                        f"'{src.parameter}' is empty."
                    )

            for translated_field, source_items in (
                (
                    "possible_lower_associations",
                    education.possible_lower_associations,
                ),
                (
                    "possible_higher_associations",
                    education.possible_higher_associations,
                ),
                ("associated_symptoms", education.associated_symptoms),
                ("influencing_factors", education.influencing_factors),
                ("threshold_contexts", education.thresholds),
                ("source_contexts", education.sources),
            ):
                if len(getattr(education_translation, translated_field)) != len(
                    source_items
                ):
                    raise ExplanationValidationError(
                        f"Translated medical education field '{translated_field}' for "
                        f"'{src.parameter}' does not preserve evidence item count."
                    )

            education_evidence = [
                education.purpose,
                education.why_tested,
                education.lower_levels,
                education.higher_levels,
                education.cannot_establish,
                *education.influencing_factors,
                *[item.statement for item in education.possible_lower_associations],
                *[item.statement for item in education.possible_higher_associations],
                *[item.statement for item in education.associated_symptoms],
                *[
                    " ".join(
                        filter(
                            None,
                            [source.section, source.population_context],
                        )
                    )
                    for source in education.sources
                ],
                *[
                    " ".join(
                        filter(
                            None,
                            [
                                threshold.label,
                                threshold.value,
                                threshold.unit,
                                threshold.population_context,
                            ],
                        )
                    )
                    for threshold in education.thresholds
                ],
            ]
            translated_education_text = [
                education_translation.purpose,
                education_translation.why_tested,
                education_translation.lower_levels,
                education_translation.higher_levels,
                education_translation.cannot_establish,
                *education_translation.influencing_factors,
                *education_translation.possible_lower_associations,
                *education_translation.possible_higher_associations,
                *education_translation.associated_symptoms,
                *education_translation.threshold_contexts,
                *education_translation.source_contexts,
            ]
            _check_safety_text(translated_education_text)
            allowed_education_numbers = set(
                _numeric_tokens(" ".join(education_evidence))
            )
            allowed_education_numbers.update(
                _numeric_tokens(
                    " ".join(
                        filter(
                            None,
                            [
                                src.value,
                                src.unit,
                                src.reference_range,
                                src.result_flag,
                            ],
                        )
                    )
                )
            )
            if not set(
                _numeric_tokens(" ".join(translated_education_text))
            ).issubset(allowed_education_numbers):
                raise ExplanationValidationError(
                    f"Translated medical education for '{src.parameter}' introduced "
                    "an unsupported number."
                )

        for field_name, evidence_text in (
            ("lower_level_explanation", education.lower_levels),
            ("higher_level_explanation", education.higher_levels),
        ):
            translated = getattr(item, field_name)
            if translated:
                allowed_numbers = set(_numeric_tokens(evidence_text))
                if not set(_numeric_tokens(translated)).issubset(allowed_numbers):
                    raise ExplanationValidationError(
                        f"Translated {field_name} for '{src.parameter}' introduced an unsupported number."
                    )

        xai_calc_numbers = set(
            _normalized_numeric_tokens(
                " ".join(
                    filter(
                        None,
                        [
                            src.parameter,
                            src.value,
                            src.unit,
                            src.reference_range,
                            src.result_flag,
                            xai.calculation.limit_value,
                            xai.calculation.observed_value,
                            xai.calculation.difference,
                            xai.calculation.absolute_difference,
                            xai.calculation.percentage_deviation_label,
                            xai.calculation.boundary_margin,
                            xai.calculation.boundary_margin_label,
                            xai.calculation.formula,
                            xai.range_indicator.distance_label,
                            *xai.calculation.step_by_step,
                        ],
                    )
                )
            )
        )
        related_numbers = set(
            _normalized_numeric_tokens(
                " ".join(
                    filter(
                        None,
                        [
                            val
                            for rp in xai.related_parameters
                            for val in (rp.parameter, rp.value, rp.unit, rp.reference_range, rp.result_flag)
                        ],
                    )
                )
            )
        )

        if item.personalized_summary:
            if not _normalized_numeric_tokens(item.personalized_summary).issubset(xai_calc_numbers):
                raise ExplanationValidationError(
                    f"Personalized summary for '{src.parameter}' introduced an unsupported number."
                )

        if item.level_2_report:
            allowed_l2_numbers = set(xai_calc_numbers) | related_numbers
            if education.cannot_establish:
                allowed_l2_numbers.update(
                    _normalized_numeric_tokens(education.cannot_establish)
                )
            if education.thresholds:
                allowed_l2_numbers.update(
                    _normalized_numeric_tokens(
                        " ".join(
                            filter(
                                None,
                                [
                                    t.value
                                    for t in education.thresholds
                                ],
                            )
                        )
                    )
                )
            if not _normalized_numeric_tokens(item.level_2_report).issubset(allowed_l2_numbers):
                raise ExplanationValidationError(
                    f"Report interpretation level_2_report for '{src.parameter}' introduced an unsupported number."
                )

        if item.related_context_summary:
            allowed_rel_numbers = set(xai_calc_numbers) | related_numbers
            if not _normalized_numeric_tokens(item.related_context_summary).issubset(allowed_rel_numbers):
                raise ExplanationValidationError(
                    f"Related context summary for '{src.parameter}' introduced an unsupported number."
                )

        validated_params.append(
            item.model_copy(
                update={
                    "parameter": src.parameter,
                    "result": src.value,
                    "unit": src.unit,
                    "reference_range": src.reference_range,
                    "source_flag": src.result_flag,
                }
            )
        )

    shared_allowed_terms = [
        term
        for source in expected_parameters
        for term in (
            source.parameter,
            source.value,
            source.unit,
            source.reference_range,
            source.result_flag,
        )
        if term
    ]
    language_fields: list[tuple[str, str, Iterable[str]]] = [
        ("summary", candidate.summary, shared_allowed_terms),
        *[
            (f"important_notes[{index}]", text, shared_allowed_terms)
            for index, text in enumerate(candidate.important_notes)
        ],
        *[
            (f"missing_information[{index}]", text, shared_allowed_terms)
            for index, text in enumerate(candidate.missing_information)
        ],
    ]
    if language == "en":
        language_fields.append(("disclaimer", candidate.disclaimer, ()))
    for item in candidate.parameters:
        source = expected_by_key[item.parameter.strip().lower()]
        allowed_terms = [
            term
            for term in (
                source.parameter,
                source.value,
                source.unit,
                source.reference_range,
                source.result_flag,
                *(rp.parameter for rp in evaluate_parameter_xai(source, all_params).related_parameters),
            )
            if term
        ]
        language_fields.extend(
            (
                f"{item.parameter}.{field_name}",
                getattr(item, field_name),
                allowed_terms,
            )
            for field_name in (
                "what_it_measures",
                "simple_explanation",
                "educational_significance",
                "what_this_does_not_tell_us",
                "additional_context_note",
                "lower_level_explanation",
                "higher_level_explanation",
                "personalized_summary",
                "unit_explanation",
                "level_1_simple",
                "level_2_report",
                "level_3_scientific",
                "related_context_summary",
            )
        )
        language_fields.extend(
            (f"{item.parameter}.limitations[{index}]", text, allowed_terms)
            for index, text in enumerate(item.limitations)
        )
        translation = item.medical_education_translation
        if translation is not None:
            for field_name in (
                "purpose",
                "why_tested",
                "lower_levels",
                "higher_levels",
                "cannot_establish",
            ):
                language_fields.append(
                    (
                        f"{item.parameter}.medical_education_translation.{field_name}",
                        getattr(translation, field_name),
                        allowed_terms,
                    )
                )
            for field_name in (
                "possible_lower_associations",
                "possible_higher_associations",
                "associated_symptoms",
                "influencing_factors",
                "threshold_contexts",
                "source_contexts",
            ):
                language_fields.extend(
                    (
                        f"{item.parameter}.medical_education_translation.{field_name}[{index}]",
                        text,
                        allowed_terms,
                    )
                    for index, text in enumerate(getattr(translation, field_name))
                )
    for field_name, text, allowed_terms in language_fields:
        _validate_requested_language(text, field_name, language, allowed_terms)

    # Sort returned items back into exact source extraction order
    order_index = {p.parameter.strip().lower(): i for i, p in enumerate(expected_parameters)}
    validated_params.sort(key=lambda item: order_index[item.parameter.strip().lower()])

    if language == "en":
        disclaimer = candidate.disclaimer.strip() or EDUCATIONAL_DISCLAIMER
        if (
            "not a diagnosis" not in disclaimer.lower()
            and "educational" not in disclaimer.lower()
        ):
            disclaimer = f"{disclaimer} {EDUCATIONAL_DISCLAIMER}"
    else:
        disclaimer = _LOCALIZED_EDUCATIONAL_DISCLAIMERS[language]

    return candidate.model_copy(
        update={
            "parameters": validated_params,
            "disclaimer": disclaimer[:500],
        }
    )
