"""Orchestrated explanation service with DB caching, deduplication locks, chunking, and strict fallback waterfall."""

import asyncio
import hashlib
import json
import logging
import re
import threading
import time
import uuid
from fastapi import HTTPException, status

from app.core.config import (
    AI_EXPLANATION_VERSION,
    AI_EXPLANATIONS_ENABLED,
    AI_MAX_PARAMETERS_PER_CALL,
)
from app.db.database import get_db_connection, utc_now_iso
from app.schemas.explanation import (
    DeterministicParameterXAI,
    DeterministicReportOverviewXAI,
    DeterministicReportXAIResponse,
    ExplanationLanguage,
    ProviderAttemptSummary,
    ReportExplanationResponse,
    StructuredExplanationOutput,
)
from app.schemas.report import ParameterRecord, ReportExtractionResponse
from app.services.ai_providers import (
    BaseAIProvider,
    LocalDeterministicProvider,
    ProviderCallError,
    TELEMETRY_REGISTRY,
    build_configured_providers,
    capture_provider_http_attempts,
    explanation_prompt_context,
)
from app.services.ai_validator import (
    EDUCATIONAL_DISCLAIMER,
    ExplanationValidationError,
    ExplanationOutputFormatError,
    has_requested_language_script,
    report_parameters_context,
    validate_explanation_against_source,
)
from app.services.report_store import get_user_report_by_id
from app.services.explanation_depth import build_progressive_depth
from app.services.medical_knowledge import (
    lookup_medical_education,
    with_report_context,
)
from app.services.xai_engine import (
    build_deterministic_report_xai,
    evaluate_parameter_xai,
    lookup_educational_purpose,
)

logger = logging.getLogger("hermeneus.explanation_service")
_INFLIGHT_GUARD_LOCK = threading.Lock()
_INFLIGHT_LOCKS: dict[tuple[str, str, str], asyncio.Lock] = {}

_STATUS_PROSE_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "above_range": "above the reference range",
        "below_range": "below the reference range",
        "within_range": "within the reference range",
        "range_unavailable": "without a reference interval",
        "missing_value": "not reported",
        "qualitative_reported": "qualitatively reported",
        "flag_only": "flagged on the report",
        "flagged": "flagged on the report",
        "ambiguous_conflict": "conflicting in the report",
    },
    "hi": {
        "above_range": "निर्धारित सीमा से अधिक",
        "below_range": "निर्धारित सीमा से कम",
        "within_range": "निर्धारित सीमा के भीतर",
        "range_unavailable": "निर्धारित सीमा उपलब्ध नहीं",
        "missing_value": "दर्ज नहीं",
        "qualitative_reported": "गुणात्मक रूप से दर्ज",
        "flag_only": "रिपोर्ट में चिह्नित",
        "flagged": "रिपोर्ट में चिह्नित",
        "ambiguous_conflict": "रिपोर्ट में परस्पर विरोधी",
    },
    "gu": {
        "above_range": "સંદર્ભ મર્યાદા કરતાં વધુ",
        "below_range": "સંદર્ભ મર્યાદા કરતાં ઓછું",
        "within_range": "સંદર્ભ મર્યાદાની અંદર",
        "range_unavailable": "સંદર્ભ મર્યાદા ઉપલબ્ધ નથી",
        "missing_value": "નોંધાયેલ નથી",
        "qualitative_reported": "ગુણાત્મક રીતે નોંધાયેલ",
        "flag_only": "અહેવાલમાં ચિહ્નિત",
        "flagged": "અહેવાલમાં ચિહ્નિત",
        "ambiguous_conflict": "અહેવાલમાં પરસ્પર વિરોધી",
    },
}

_RAW_STATUS_TOKEN_RE = re.compile(
    r"(['\"`]?)\b("
    r"above_range|below_range|within_range|range_unavailable|"
    r"missing_value|qualitative_reported|flag_only|ambiguous_conflict"
    r")\b\1"
)


_PROMPT_KEY_LEAK_REPLACEMENTS: dict[str, dict[str, str]] = {
    "en": {
        "related_in_report_details": "the same-report panel context",
        "related_in_report": "other parameters in this report",
        "verified_medical_education": "verified medical evidence",
        "calculation_steps": "the calculation details",
        "boundary_margin_label": "the boundary margin",
        "boundary_margin": "the boundary margin",
        "deterministic_status": "the report-based status",
        "why_classified": "the comparison summary",
    },
    "hi": {
        "related_in_report_details": "इस रिपोर्ट के संबंधित परिणाम",
        "related_in_report": "इस रिपोर्ट के अन्य परिणाम",
        "verified_medical_education": "सत्यापित चिकित्सीय साक्ष्य",
        "calculation_steps": "गणना के विवरण",
        "boundary_margin_label": "सीमा से अंतर",
        "boundary_margin": "सीमा से अंतर",
        "deterministic_status": "रिपोर्ट आधारित स्थिति",
        "why_classified": "तुलना का सारांश",
    },
    "gu": {
        "related_in_report_details": "આ અહેવાલનાં સંબંધિત પરિણામો",
        "related_in_report": "આ અહેવાલનાં અન્ય પરિણામો",
        "verified_medical_education": "ચકાસાયેલ તબીબી પુરાવા",
        "calculation_steps": "ગણતરીની વિગતો",
        "boundary_margin_label": "મર્યાદાથી અંતર",
        "boundary_margin": "મર્યાદાથી અંતર",
        "deterministic_status": "અહેવાલ આધારિત સ્થિતિ",
        "why_classified": "સરખામણીનો સારાંશ",
    },
}

_PROMPT_KEY_LEAK_RE = re.compile(
    r"(['\"`]?)\b("
    r"related_in_report_details|related_in_report|"
    r"verified_medical_education|calculation_steps|"
    r"boundary_margin_label|boundary_margin|"
    r"deterministic_status|why_classified"
    r")\b\1"
)


def _humanize_status_tokens(text: str, language: ExplanationLanguage) -> str:
    """Replace leaked internal snake_case status or prompt keys in user-facing prose without changing meaning."""
    if not text:
        return text
    labels = _STATUS_PROSE_LABELS.get(language, _STATUS_PROSE_LABELS["en"])
    cleaned = _RAW_STATUS_TOKEN_RE.sub(
        lambda m: labels.get(m.group(2), m.group(2).replace("_", " ")),
        text,
    )
    key_labels = _PROMPT_KEY_LEAK_REPLACEMENTS.get(
        language, _PROMPT_KEY_LEAK_REPLACEMENTS["en"]
    )
    return _PROMPT_KEY_LEAK_RE.sub(
        lambda m: key_labels.get(m.group(2), m.group(2).replace("_", " ")),
        cleaned,
    )


def _get_inflight_lock(user_id: str, report_id: str, scope_key: str) -> asyncio.Lock:
    key = (user_id, report_id, scope_key)
    with _INFLIGHT_GUARD_LOCK:
        lock = _INFLIGHT_LOCKS.get(key)
        if lock is None:
            lock = asyncio.Lock()
            _INFLIGHT_LOCKS[key] = lock
        return lock


def _compute_source_data_sha256(
    report: ReportExtractionResponse,
    target_parameters: list[ParameterRecord],
) -> str:
    """Fingerprint extracted parameters and clinical sections so stale caches invalidate if source changes."""
    payload = {
        "report_type": report.report_type,
        "report_specimen": (getattr(getattr(report, "metadata", None), "fields", None) or {}).get("specimen"),
        "parameters": [p.model_dump(mode="json") for p in target_parameters],
        "narrative_findings": [nf.model_dump(mode="json") for nf in report.narrative_findings],
        "antibiotic_sensitivity_panels": [
            panel.model_dump(mode="json")
            for panel in report.antibiotic_sensitivity_panels
        ],
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _load_cached_explanation(
    user_id: str,
    report_id: str,
    scope_key: str,
    expected_source_sha256: str,
    version: str = AI_EXPLANATION_VERSION,
) -> dict | None:
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT provider_used, model_used, fallback_occurred, explanation_json, updated_at, source_data_sha256
            FROM report_explanations
            WHERE user_id = ? AND report_id = ? AND explanation_version = ? AND scope_key = ?
            """,
            (user_id, report_id, version, scope_key),
        ).fetchone()
        if row is None:
            return None
        row_dict = dict(row)
        stored_hash = row_dict.get("source_data_sha256") or ""
        if stored_hash != expected_source_sha256:
            return None
        return row_dict


def _save_cached_explanation(
    *,
    user_id: str,
    report_id: str,
    scope_key: str,
    source_data_sha256: str,
    provider_used: str,
    model_used: str,
    fallback_occurred: bool,
    explanation: StructuredExplanationOutput,
    version: str = AI_EXPLANATION_VERSION,
) -> str:
    now = utc_now_iso()
    exp_id = str(uuid.uuid4())
    payload_json = explanation.model_dump_json()

    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO report_explanations (
                id, report_id, user_id, explanation_version, scope_key,
                source_data_sha256, provider_used, model_used, fallback_occurred,
                explanation_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(report_id, user_id, explanation_version, scope_key)
            DO UPDATE SET
                source_data_sha256 = excluded.source_data_sha256,
                provider_used = excluded.provider_used,
                model_used = excluded.model_used,
                fallback_occurred = excluded.fallback_occurred,
                explanation_json = excluded.explanation_json,
                updated_at = excluded.updated_at
            """,
            (
                exp_id,
                report_id,
                user_id,
                version,
                scope_key,
                source_data_sha256,
                provider_used,
                model_used,
                1 if fallback_occurred else 0,
                payload_json,
                now,
                now,
            ),
        )
        conn.execute(
            """
            INSERT INTO activity_logs (user_id, report_id, action, summary, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                report_id,
                "explanation_generated",
                f"Generated educational explanation ({scope_key}) via {provider_used}",
                now,
            ),
        )
    return now


def _resolve_target_scope(
    report: ReportExtractionResponse,
    parameter: str | None,
    language: ExplanationLanguage = "en",
) -> tuple[str, str | None, list[ParameterRecord]]:
    if parameter is None or not parameter.strip():
        return f"full:{language}", None, report.parameters

    needle = parameter.strip().lower()
    for rec in report.parameters:
        if rec.parameter.strip().lower() == needle:
            return f"param:{needle}:{language}", rec.parameter, [rec]

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Requested parameter was not found in this report.",
    )


def _merge_chunked_outputs(
    outputs: list[StructuredExplanationOutput],
    *,
    report: ReportExtractionResponse,
    provider_name: str,
    language: ExplanationLanguage = "en",
) -> StructuredExplanationOutput:
    if len(outputs) == 1:
        return outputs[0]

    combined_params = []
    notes: list[str] = []
    missing_info: list[str] = []
    seen_notes: set[str] = set()
    seen_missing: set[str] = set()

    for out in outputs:
        combined_params.extend(out.parameters)
        for note in out.important_notes:
            if note not in seen_notes and len(notes) < 12:
                seen_notes.add(note)
                notes.append(note)
        for item in out.missing_information:
            if item not in seen_missing and len(missing_info) < 15:
                seen_missing.add(item)
                missing_info.append(item)

    total_count = len(combined_params)
    missing_val_count = sum(1 for p in combined_params if p.result is None)
    no_range_count = sum(
        1 for p in combined_params if p.result is not None and p.reference_range is None
    )
    flagged_count = sum(
        1 for p in combined_params if p.status in {"below_range", "above_range", "flagged"}
    )

    if language != "en":
        summaries = list(
            dict.fromkeys(out.summary.strip() for out in outputs if out.summary.strip())
        )
        summary = " ".join(summaries)
    elif provider_name == "local_deterministic":
        summary = (
            f"Generated plain-language educational summaries for {total_count} extracted "
            "laboratory item(s) directly from your uploaded report without external AI inference."
        )
    else:
        summary = (
            f"Plain-language educational overview covering all {total_count} extracted "
            f"laboratory parameters from this {report.report_type.replace('_', ' ')}."
        )
        if flagged_count:
            summary += f" {flagged_count} item(s) fall outside printed intervals or carry lab flags."

    if missing_val_count or no_range_count:
        summary += (
            f" Note: {missing_val_count} item(s) have missing values and "
            f"{no_range_count} item(s) lack printed reference intervals."
        )

    if report.antibiotic_sensitivity_panels:
        ab_count = sum(p.total_count for p in report.antibiotic_sensitivity_panels)
        summary += f" {ab_count} antibiotic susceptibility entries remain in their dedicated panel."

    return StructuredExplanationOutput(
        summary=summary[:1500],
        parameters=combined_params,
        important_notes=notes,
        missing_information=missing_info,
        disclaimer=outputs[0].disclaimer,
    )


def _build_empty_report_explanation(
    report: ReportExtractionResponse,
) -> StructuredExplanationOutput:
    reported = sum(1 for nf in report.narrative_findings if nf.status == "reported")
    ab_entries = sum(p.total_count for p in report.antibiotic_sensitivity_panels)
    summary = (
        f"This document ({report.report_type.replace('_', ' ')}) contains 0 quantitative/structured "
        f"laboratory parameters"
    )
    if ab_entries:
        summary += f", {ab_entries} antibiotic susceptibility panel entry/entries"
    if reported:
        summary += f", and {reported} narrative finding(s)"
    summary += "."

    missing_info = [
        f"{nf.label}: blank in report."
        for nf in report.narrative_findings
        if nf.status in {"missing_value", "template_placeholder"} and nf.label
    ][:15]
    notes = [
        "No structured laboratory test rows were present to explain parameter by parameter.",
        "Any preserved narrative statements and susceptibility entries remain visible in their dedicated sections.",
    ]
    return StructuredExplanationOutput(
        summary=summary,
        parameters=[],
        important_notes=notes,
        missing_information=missing_info,
        disclaimer=EDUCATIONAL_DISCLAIMER,
    )


def _enrich_with_deterministic_xai(
    explanation: StructuredExplanationOutput,
    report: ReportExtractionResponse,
    language: ExplanationLanguage = "en",
    deterministic_fallback: bool = False,
) -> tuple[StructuredExplanationOutput, DeterministicReportOverviewXAI]:
    """Attach deterministic calculations and language-safe fallback prose."""
    overview_xai, param_xais = build_deterministic_report_xai(report)
    xai_by_key: dict[str, DeterministicParameterXAI] = {
        x.parameter.strip().lower(): x for x in param_xais
    }
    rec_by_key: dict[str, ParameterRecord] = {
        r.parameter.strip().lower(): r for r in report.parameters
    }

    enriched_params = []
    for p in explanation.parameters:
        key = p.parameter.strip().lower()
        xai = xai_by_key.get(key)
        if xai is None and key in rec_by_key:
            xai = evaluate_parameter_xai(rec_by_key[key], report.parameters)
        if xai is not None:
            what_it_measures, why_checked = lookup_educational_purpose(p.parameter)
            source_record = rec_by_key.get(key)
            medical_education = lookup_medical_education(
                p.parameter,
                unit=source_record.unit if source_record else p.unit,
                remarks=source_record.remarks if source_record else None,
                section_context=getattr(source_record, "section_context", None) if source_record else None,
                report_specimen=(getattr(getattr(report, "metadata", None), "fields", None) or {}).get("specimen"),
            )
            translation = p.medical_education_translation

            def localized_or_fallback(text: str, fallback: str) -> str:
                if language == "en":
                    return text or fallback
                if has_requested_language_script(text, language):
                    return text
                return (
                    fallback
                    if has_requested_language_script(fallback, language)
                    else ""
                )

            updates: dict[str, object] = {
                "xai": xai,
                "medical_education": medical_education,
                "what_it_measures": _humanize_status_tokens(p.what_it_measures, language),
                "simple_explanation": _humanize_status_tokens(
                    p.simple_explanation, language
                ),
                "lower_level_explanation": _humanize_status_tokens(
                    localized_or_fallback(
                        p.lower_level_explanation,
                        (
                            translation.lower_levels
                            if translation
                            else medical_education.lower_levels
                        ),
                    ),
                    language,
                ),
                "higher_level_explanation": _humanize_status_tokens(
                    localized_or_fallback(
                        p.higher_level_explanation,
                        (
                            translation.higher_levels
                            if translation
                            else medical_education.higher_levels
                        ),
                    ),
                    language,
                ),
                "educational_significance": _humanize_status_tokens(
                    localized_or_fallback(
                        p.educational_significance,
                        (
                            translation.why_tested
                            if translation
                            else why_checked
                        ),
                    ),
                    language,
                ),
                "what_this_does_not_tell_us": _humanize_status_tokens(
                    localized_or_fallback(
                        p.what_this_does_not_tell_us,
                        (
                            translation.cannot_establish
                            if translation
                            else xai.what_this_does_not_tell_us
                        ),
                    ),
                    language,
                ),
                "additional_context_note": _humanize_status_tokens(
                    localized_or_fallback(
                        p.additional_context_note,
                        "",
                    ),
                    language,
                ),
                "limitations": [
                    _humanize_status_tokens(lim, language) for lim in p.limitations
                ],
            }
            if source_record is not None:
                depth = build_progressive_depth(
                    record=source_record,
                    xai=xai,
                    education=medical_education,
                    all_records=report.parameters,
                    language=language,
                )
                updates["unit_explanation"] = _humanize_status_tokens(
                    localized_or_fallback(
                        p.unit_explanation,
                        depth["unit_explanation"],
                    ),
                    language,
                )
                updates["level_1_simple"] = _humanize_status_tokens(
                    localized_or_fallback(
                        p.level_1_simple,
                        depth["level_1_simple"],
                    ),
                    language,
                )
                updates["level_2_report"] = _humanize_status_tokens(
                    localized_or_fallback(
                        p.level_2_report,
                        depth["level_2_report"],
                    ),
                    language,
                )
                updates["level_3_scientific"] = _humanize_status_tokens(
                    localized_or_fallback(
                        p.level_3_scientific,
                        depth["level_3_scientific"],
                    ),
                    language,
                )
                updates["related_context_summary"] = _humanize_status_tokens(
                    localized_or_fallback(
                        p.related_context_summary,
                        depth["related_context_summary"],
                    ),
                    language,
                )
            if deterministic_fallback and language == "en":
                updates["what_it_measures"] = what_it_measures
                updates["educational_significance"] = why_checked
            if source_record is not None:
                updates["personalized_summary"] = _humanize_status_tokens(
                    localized_or_fallback(
                        p.personalized_summary,
                        (
                            with_report_context(
                                medical_education,
                                source_record.value,
                                source_record.unit,
                                source_record.reference_range,
                                xai.classification,
                            )
                            if language == "en"
                            else ""
                        ),
                    ),
                    language,
                )
            if (
                language == "en"
                and not p.additional_context_note
                and xai.related_parameters
            ):
                rel_names = ", ".join(rp.parameter for rp in xai.related_parameters[:4])
                updates["additional_context_note"] = (
                    f"Co-occurring {xai.related_parameters[0].group} markers in this report: {rel_names}."
                )
            p = p.model_copy(update=updates)
        else:
            p = p.model_copy(
                update={
                    "what_it_measures": _humanize_status_tokens(
                        p.what_it_measures, language
                    ),
                    "simple_explanation": _humanize_status_tokens(
                        p.simple_explanation, language
                    ),
                    "personalized_summary": _humanize_status_tokens(
                        p.personalized_summary, language
                    ),
                }
            )
        enriched_params.append(p)

    return (
        explanation.model_copy(
            update={
                "summary": _humanize_status_tokens(explanation.summary, language),
                "important_notes": [
                    _humanize_status_tokens(note, language)
                    for note in explanation.important_notes
                ],
                "missing_information": [
                    _humanize_status_tokens(item, language)
                    for item in explanation.missing_information
                ],
                "parameters": enriched_params,
            }
        ),
        overview_xai,
    )


def _validation_retry_guidance(
    error: ExplanationValidationError,
    language: ExplanationLanguage = "en",
) -> str:
    message = str(error).lower()
    if "evidence item count" in message:
        return (
            "translated evidence lists must contain exactly the same number of items "
            "in the same order as the supplied source lists"
        )
    if "translated medical education" in message:
        if "unsupported number" in message:
            return (
                "in translated medical education, use only numbers from the supplied "
                "verified evidence or the exact report value, unit, and reference interval; "
                "do not add thresholds"
            )
        return (
            "include every required nonempty field in medical_education_translation, "
            "and preserve each supplied evidence list's exact item count and order"
        )
    if (
        "urine specimen context" in message
        or "incorrectly describes a blood specimen" in message
    ):
        urine_term = {"hi": "मूत्र", "gu": "મૂત્ર"}.get(language, "urine")
        return (
            "explicitly describe this as urine microscopy: include "
            f"'{urine_term}' in what_it_measures or simple_explanation and in the "
            "translated medical purpose; do not describe a blood count or CBC"
        )
    if "not written in" in message or "native script" in message:
        return "every prose field must use the requested language and native script"
    if "unsupported number" in message:
        return (
            "personalized numeric prose may use only the exact report value, unit, "
            "and reference interval; do not introduce new thresholds"
        )
    if "modified or invented" in message or "parameter count mismatch" in message:
        return (
            "copy each report parameter, value, unit, interval, and flag exactly, "
            "and return exactly one explanation per requested parameter"
        )
    return (
        "follow all supplied medical safety, source-evidence, exact-data, "
        "and requested-language constraints"
    )


def _output_format_retry_guidance(error: ExplanationOutputFormatError) -> str:
    if error.reason_code == "empty_response_content":
        return "return a nonempty JSON object matching the supplied explanation schema"
    if error.reason_code == "invalid_json":
        return "return exactly one valid JSON object without surrounding prose or markdown"
    if error.reason_code == "invalid_json_root":
        return "use a JSON object as the response root"
    return "include every required field with the correct type in the supplied JSON schema"


def _validation_failure_reason(error: ExplanationValidationError) -> str:
    message = str(error).lower()
    if "not written in" in message or "native script" in message:
        return "language_script_mismatch"
    if "evidence item count" in message:
        return "evidence_count_mismatch"
    if "medical safety filter" in message or "diagnostic or prescriptive" in message:
        return "medical_safety_rejected"
    if "translated medical education" in message:
        return "missing_translated_content"
    if any(
        marker in message
        for marker in (
            "modified or invented",
            "unsupported number",
            "result for parameter",
            "unit for parameter",
            "reference range for parameter",
            "flag for parameter",
        )
    ):
        return "source_data_mismatch"
    if any(
        marker in message
        for marker in ("parameter count mismatch", "hallucinated parameter", "duplicate parameter")
    ):
        return "parameter_set_mismatch"
    return "other_validation_failure"


async def _run_provider_in_chunks(
    provider: BaseAIProvider,
    report: ReportExtractionResponse,
    target_parameters: list[ParameterRecord],
    language: ExplanationLanguage = "en",
) -> StructuredExplanationOutput:
    chunk_size = AI_MAX_PARAMETERS_PER_CALL
    chunks = [
        target_parameters[i : i + chunk_size]
        for i in range(0, len(target_parameters), chunk_size)
    ]
    if len(chunks) == 1:
        setattr(provider, "_requested_language", language)
        setattr(provider, "_explanation_http_attempts", [])
        max_attempts = 2 if language in {"hi", "gu"} else 1
        retry_hint: str | None = None
        with capture_provider_http_attempts() as request_attempts:
            try:
                for retry in range(max_attempts):
                    setattr(provider, "_validation_retry", retry > 0)
                    setattr(provider, "_validation_retry_hint", retry_hint)
                    with explanation_prompt_context(
                        language=language,
                        validation_retry=retry > 0,
                        validation_retry_hint=retry_hint,
                    ):
                        try:
                            raw_output = await provider.generate_explanation(
                                report, chunks[0]
                            )
                        except ExplanationOutputFormatError as exc:
                            if retry + 1 < max_attempts:
                                retry_hint = _output_format_retry_guidance(exc)
                                continue
                            raise ProviderCallError(
                                "malformed_response",
                                "Provider response format did not match the explanation schema.",
                                failure_reason=exc.reason_code,
                                request_attempts=list(request_attempts),
                            ) from exc
                        except ProviderCallError as exc:
                            if exc.category == "payload_too_large" and len(chunks[0]) > 1:
                                mid = len(chunks[0]) // 2
                                left = await _run_provider_in_chunks(provider, report, chunks[0][:mid], language)
                                right = await _run_provider_in_chunks(provider, report, chunks[0][mid:], language)
                                return _merge_chunked_outputs(
                                    [left, right],
                                    report=report,
                                    provider_name=provider.name,
                                    language=language,
                                )
                            raise
                        try:
                            with report_parameters_context(
                                getattr(report, "parameters", None)
                            ):
                                return validate_explanation_against_source(
                                    raw_output,
                                    chunks[0],
                                    language,
                                )
                        except ExplanationValidationError as exc:
                            if retry + 1 >= max_attempts:
                                raise
                            retry_hint = _validation_retry_guidance(exc, language)
            finally:
                setattr(provider, "_explanation_http_attempts", list(request_attempts))
                setattr(provider, "_validation_retry", False)
                setattr(provider, "_validation_retry_hint", None)
        raise ExplanationValidationError(
            "Provider response failed requested-language validation."
        )

    # Bounded concurrency (3 parallel chunks) balances speed with free-tier rate/RPM limits
    semaphore = asyncio.Semaphore(3)
    chunk_http_attempts = []

    async def _explain_chunk(
        chunk: list[ParameterRecord],
    ) -> StructuredExplanationOutput:
        max_attempts = 2 if language in {"hi", "gu"} else 1
        retry_hint: str | None = None
        async with semaphore:
            with capture_provider_http_attempts() as request_attempts:
                setattr(provider, "_requested_language", language)
                try:
                    for retry in range(max_attempts):
                        with explanation_prompt_context(
                            language=language,
                            validation_retry=retry > 0,
                            validation_retry_hint=retry_hint,
                        ):
                            try:
                                raw_output = await provider.generate_explanation(
                                    report, chunk
                                )
                            except ExplanationOutputFormatError as exc:
                                if retry + 1 < max_attempts:
                                    retry_hint = _output_format_retry_guidance(exc)
                                    continue
                                raise ProviderCallError(
                                    "malformed_response",
                                    "Provider response format did not match the explanation schema.",
                                    failure_reason=exc.reason_code,
                                    request_attempts=list(request_attempts),
                                ) from exc
                            try:
                                with report_parameters_context(
                                    getattr(report, "parameters", None)
                                ):
                                    return validate_explanation_against_source(
                                        raw_output,
                                        chunk,
                                        language,
                                    )
                            except ExplanationValidationError as exc:
                                if retry + 1 >= max_attempts:
                                    raise
                                retry_hint = _validation_retry_guidance(exc, language)
                    raise ExplanationValidationError(
                        "Provider response failed requested-language validation."
                    )
                finally:
                    chunk_http_attempts.extend(request_attempts)

    async def _explain_chunk_adaptive(
        chunk: list[ParameterRecord],
    ) -> list[StructuredExplanationOutput]:
        try:
            return [await _explain_chunk(chunk)]
        except ProviderCallError as exc:
            if exc.category == "payload_too_large" and len(chunk) > 1:
                mid = len(chunk) // 2
                left = await _explain_chunk_adaptive(chunk[:mid])
                right = await _explain_chunk_adaptive(chunk[mid:])
                return left + right
            raise

    try:
        nested_chunks = await asyncio.gather(
            *(_explain_chunk_adaptive(chunk) for chunk in chunks)
        )
        validated_chunks = [item for group in nested_chunks for item in group]
    finally:
        setattr(provider, "_explanation_http_attempts", chunk_http_attempts)
    return _merge_chunked_outputs(
        list(validated_chunks),
        report=report,
        provider_name=provider.name,
        language=language,
    )


def get_report_deterministic_xai(
    *,
    user_id: str,
    report_id: str,
    language: ExplanationLanguage = "en",
) -> DeterministicReportXAIResponse:
    """Return immediate (<15ms) deterministic Layer-1 XAI overview, math, and any cached AI payloads."""
    started = time.monotonic()
    report = get_user_report_by_id(user_id=user_id, report_id=report_id)
    overview_xai, param_xais = build_deterministic_report_xai(report)
    record_by_key = {
        record.parameter.strip().lower(): record
        for record in report.parameters
    }
    unit_by_key = {
        key: record.unit for key, record in record_by_key.items()
    }
    param_xais = [
        item.model_copy(
            update={
                "medical_education_sources": lookup_medical_education(
                    item.parameter,
                    unit=(
                        rec.unit
                        if (rec := record_by_key.get(item.parameter.strip().lower()))
                        else None
                    ),
                    remarks=rec.remarks if rec else None,
                    section_context=getattr(rec, "section_context", None) if rec else None,
                    report_specimen=(getattr(getattr(report, "metadata", None), "fields", None) or {}).get("specimen"),
                ).sources
            }
        )
        for item in param_xais
    ]

    cached_full = get_cached_report_explanation(
        user_id=user_id,
        report_id=report_id,
        parameter=None,
        language=language,
        record_metrics=False,
    )

    cached_params: dict[str, ReportExplanationResponse] = {}
    if cached_full is None:
        with get_db_connection() as conn:
            rows = conn.execute(
                """
                SELECT scope_key, provider_used, model_used, fallback_occurred,
                       explanation_json, updated_at, source_data_sha256
                FROM report_explanations
                WHERE user_id = ? AND report_id = ? AND explanation_version = ?
                  AND scope_key LIKE 'param:%'
                """,
                (user_id, report_id, AI_EXPLANATION_VERSION),
            ).fetchall()
        rec_by_key = {r.parameter.strip().lower(): r for r in report.parameters}
        for row in rows:
            scope_suffix = row["scope_key"][len("param:") :].strip().lower()
            if not scope_suffix.endswith(f":{language}"):
                continue
            param_key = scope_suffix[: -(len(language) + 1)]
            rec = rec_by_key.get(param_key)
            if rec is None:
                continue
            expected_digest = _compute_source_data_sha256(report, [rec])
            if (row["source_data_sha256"] or "") != expected_digest:
                continue
            parsed = StructuredExplanationOutput.model_validate_json(row["explanation_json"])
            prov = row["provider_used"]
            enriched, _ = _enrich_with_deterministic_xai(
                parsed,
                report,
                language,
                deterministic_fallback=prov == "local_deterministic",
            )
            cached_params[param_key] = ReportExplanationResponse(
                report_id=report_id,
                scope="single_parameter",
                target_parameter=rec.parameter,
                explanation_version=AI_EXPLANATION_VERSION,
                provider_used=prov,
                model_used=row["model_used"],
                fallback_occurred=bool(row["fallback_occurred"]),
                is_deterministic_fallback=(prov == "local_deterministic"),
                fallback_reason=(
                    "External AI providers were unavailable when cached."
                    if row["fallback_occurred"]
                    else None
                ),
                cached=True,
                cache_status="hit",
                generated_at=row["updated_at"],
                total_duration_ms=0,
                attempt_trail=[],
                report_overview_xai=overview_xai,
                explanation=enriched,
            )

    return DeterministicReportXAIResponse(
        report_id=report_id,
        generated_ms=max(1, int((time.monotonic() - started) * 1000)),
        report_overview_xai=overview_xai,
        parameters_xai=param_xais,
        cached_full_explanation=cached_full,
        cached_parameter_explanations=cached_params,
    )


def get_cached_report_explanation(
    *,
    user_id: str,
    report_id: str,
    parameter: str | None = None,
    language: ExplanationLanguage = "en",
    record_metrics: bool = True,
) -> ReportExplanationResponse | None:
    report = get_user_report_by_id(user_id=user_id, report_id=report_id)
    scope_key, canonical_param, target_parameters = _resolve_target_scope(
        report, parameter, language
    )
    target_digest = _compute_source_data_sha256(report, target_parameters)

    cached_row = _load_cached_explanation(user_id, report_id, scope_key, target_digest)
    if cached_row is not None:
        try:
            parsed = StructuredExplanationOutput.model_validate_json(cached_row["explanation_json"])
            prov = cached_row["provider_used"]
            with report_parameters_context(getattr(report, "parameters", None)):
                validated_cached = validate_explanation_against_source(
                    parsed,
                    target_parameters,
                    language,
                )
        except (ExplanationValidationError, ValueError) as exc:
            logger.warning(
                "Ignoring invalid cached explanation report_id=%s scope=%s reason=%s",
                report_id,
                scope_key,
                exc,
            )
            return None
        enriched, overview_xai = _enrich_with_deterministic_xai(
            validated_cached,
            report,
            language,
            deterministic_fallback=prov == "local_deterministic",
        )
        fb = bool(cached_row["fallback_occurred"])
        if record_metrics:
            TELEMETRY_REGISTRY.record_explanation_served(cached=True, fallback=fb)
        return ReportExplanationResponse(
            report_id=report_id,
            scope="single_parameter" if canonical_param else "full",
            target_parameter=canonical_param,
            explanation_version=AI_EXPLANATION_VERSION,
            provider_used=prov,
            model_used=cached_row["model_used"],
            fallback_occurred=fb,
            is_deterministic_fallback=(prov == "local_deterministic"),
            fallback_reason="Served from cached fallback response." if fb else None,
            cached=True,
            cache_status="hit",
            generated_at=cached_row["updated_at"],
            total_duration_ms=0,
            attempt_trail=[],
            report_overview_xai=overview_xai,
            explanation=enriched,
        )

    # If full explanation is already cached and matches current source data hash, serve cleanly
    if canonical_param is not None:
        full_digest = _compute_source_data_sha256(report, report.parameters)
        full_row = _load_cached_explanation(
            user_id, report_id, f"full:{language}", full_digest
        )
        if full_row is not None:
            full_parsed = StructuredExplanationOutput.model_validate_json(
                full_row["explanation_json"]
            )
            matched = [
                p
                for p in full_parsed.parameters
                if p.parameter.strip().lower() == canonical_param.strip().lower()
            ]
            if matched:
                single_out = StructuredExplanationOutput(
                    summary=matched[0].simple_explanation,
                    parameters=matched,
                    important_notes=full_parsed.important_notes,
                    missing_information=[],
                    disclaimer=full_parsed.disclaimer,
                )
                prov = full_row["provider_used"]
                enriched, overview_xai = _enrich_with_deterministic_xai(
                    single_out,
                    report,
                    language,
                    deterministic_fallback=prov == "local_deterministic",
                )
                fb = bool(full_row["fallback_occurred"])
                if record_metrics:
                    TELEMETRY_REGISTRY.record_explanation_served(cached=True, fallback=fb)
                return ReportExplanationResponse(
                    report_id=report_id,
                    scope="single_parameter",
                    target_parameter=canonical_param,
                    explanation_version=AI_EXPLANATION_VERSION,
                    provider_used=prov,
                    model_used=full_row["model_used"],
                    fallback_occurred=fb,
                    is_deterministic_fallback=(prov == "local_deterministic"),
                    fallback_reason="Served from cached fallback response." if fb else None,
                    cached=True,
                    cache_status="hit",
                    generated_at=full_row["updated_at"],
                    total_duration_ms=0,
                    attempt_trail=[],
                    report_overview_xai=overview_xai,
                    explanation=enriched,
                )

    return None


async def generate_report_explanation(
    *,
    user_id: str,
    report_id: str,
    parameter: str | None = None,
    regenerate: bool = False,
    language: ExplanationLanguage = "en",
    providers_override: list[BaseAIProvider] | None = None,
) -> ReportExplanationResponse:
    if not AI_EXPLANATIONS_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Educational explanation service is currently disabled by server configuration.",
        )

    overall_started = time.monotonic()
    report = get_user_report_by_id(user_id=user_id, report_id=report_id)
    scope_key, canonical_param, target_parameters = _resolve_target_scope(
        report, parameter, language
    )
    source_sha256 = _compute_source_data_sha256(report, target_parameters)

    if not regenerate:
        existing = get_cached_report_explanation(
            user_id=user_id,
            report_id=report_id,
            parameter=parameter,
            language=language,
        )
        if existing is not None:
            return existing

    lock = _get_inflight_lock(user_id, report_id, scope_key)
    async with lock:
        if not regenerate:
            existing_after_lock = get_cached_report_explanation(
                user_id=user_id,
                report_id=report_id,
                parameter=parameter,
                language=language,
            )
            if existing_after_lock is not None:
                return existing_after_lock

        if len(target_parameters) == 0:
            empty_out = _build_empty_report_explanation(report)
            enriched_empty, overview_xai = _enrich_with_deterministic_xai(
                empty_out, report, language
            )
            local = LocalDeterministicProvider()
            ts = _save_cached_explanation(
                user_id=user_id,
                report_id=report_id,
                scope_key=scope_key,
                source_data_sha256=source_sha256,
                provider_used=local.name,
                model_used=local.model,
                fallback_occurred=False,
                explanation=enriched_empty,
            )
            TELEMETRY_REGISTRY.record_explanation_served(cached=False, fallback=False)
            return ReportExplanationResponse(
                report_id=report_id,
                scope="full",
                target_parameter=None,
                explanation_version=AI_EXPLANATION_VERSION,
                provider_used=local.name,
                model_used=local.model,
                fallback_occurred=False,
                is_deterministic_fallback=True,
                fallback_reason=None,
                cached=False,
                cache_status="miss",
                generated_at=ts,
                total_duration_ms=int((time.monotonic() - overall_started) * 1000),
                attempt_trail=[
                    ProviderAttemptSummary(
                        provider=local.name,
                        model=local.model,
                        outcome="success",
                        latency_ms=0,
                    )
                ],
                report_overview_xai=overview_xai,
                explanation=enriched_empty,
            )

        providers = (
            providers_override
            if providers_override is not None
            else build_configured_providers()
        )
        primary_name = providers[0].name if providers else None
        attempt_trail: list[ProviderAttemptSummary] = []
        primary_error_category: str | None = None
        primary_error_message: str | None = None

        for provider in providers:
            if not provider.enabled:
                attempt_trail.append(
                    ProviderAttemptSummary(
                        provider=provider.name,
                        model=provider.model,
                        outcome="skipped_disabled",
                    )
                )
                continue

            if not provider.configured:
                attempt_trail.append(
                    ProviderAttemptSummary(
                        provider=provider.name,
                        model=provider.model,
                        outcome="skipped_unconfigured",
                    )
                )
                continue

            if TELEMETRY_REGISTRY.cooldown_remaining(provider.name) > 0:
                attempt_trail.append(
                    ProviderAttemptSummary(
                        provider=provider.name,
                        model=provider.model,
                        outcome="skipped_cooldown",
                    )
                )
                continue

            started = time.monotonic()
            try:
                validated = await _run_provider_in_chunks(
                    provider, report, target_parameters, language
                )
                enriched_validated, overview_xai = _enrich_with_deterministic_xai(
                    validated,
                    report,
                    language,
                    deterministic_fallback=provider.name == "local_deterministic",
                )
                latency_ms = int((time.monotonic() - started) * 1000)
                TELEMETRY_REGISTRY.record_success(provider.name, latency_ms)
                attempt_trail.append(
                    ProviderAttemptSummary(
                        provider=provider.name,
                        model=provider.model,
                        outcome="success",
                        request_attempts=getattr(
                            provider, "_explanation_http_attempts", []
                        ),
                        latency_ms=latency_ms,
                    )
                )
                fallback_occurred = bool(primary_name and provider.name != primary_name)
                generated_at = _save_cached_explanation(
                    user_id=user_id,
                    report_id=report_id,
                    scope_key=scope_key,
                    source_data_sha256=source_sha256,
                    provider_used=provider.name,
                    model_used=provider.model,
                    fallback_occurred=fallback_occurred,
                    explanation=enriched_validated,
                )
                TELEMETRY_REGISTRY.record_explanation_served(
                    cached=False, fallback=fallback_occurred
                )
                return ReportExplanationResponse(
                    report_id=report_id,
                    scope="single_parameter" if canonical_param else "full",
                    target_parameter=canonical_param,
                    explanation_version=AI_EXPLANATION_VERSION,
                    provider_used=provider.name,
                    model_used=provider.model,
                    fallback_occurred=fallback_occurred,
                    is_deterministic_fallback=(provider.name == "local_deterministic"),
                    fallback_reason=(
                        f"{primary_error_category}: {primary_error_message}"
                        if fallback_occurred and primary_error_category
                        else None
                    ),
                    cached=False,
                    cache_status="miss",
                    generated_at=generated_at,
                    total_duration_ms=int((time.monotonic() - overall_started) * 1000),
                    attempt_trail=attempt_trail,
                    report_overview_xai=overview_xai,
                    explanation=enriched_validated,
                )
            except ProviderCallError as exc:
                latency_ms = int((time.monotonic() - started) * 1000)
                if primary_error_category is None:
                    primary_error_category = exc.category
                    primary_error_message = str(exc)
                TELEMETRY_REGISTRY.record_failure(
                    provider.name,
                    exc.category,
                    latency_ms,
                    trigger_cooldown=exc.trigger_cooldown,
                    immediate_cooldown=(exc.category == "auth_error"),
                    failure_reason=exc.failure_reason,
                    provider_status_code=exc.provider_status_code,
                )
                attempt_trail.append(
                    ProviderAttemptSummary(
                        provider=provider.name,
                        model=provider.model,
                        outcome=_map_error_to_outcome(exc.category),
                        error_category=exc.category,
                        failure_reason=exc.failure_reason,
                        provider_status_code=exc.provider_status_code,
                        request_attempts=getattr(
                            provider, "_explanation_http_attempts", []
                        ),
                        latency_ms=latency_ms,
                    )
                )
            except ExplanationValidationError as exc:
                latency_ms = int((time.monotonic() - started) * 1000)
                if primary_error_category is None:
                    primary_error_category = "validation_rejected"
                    primary_error_message = str(exc)
                TELEMETRY_REGISTRY.record_failure(
                    provider.name,
                    "validation_rejected",
                    latency_ms,
                    trigger_cooldown=True,
                    failure_reason=_validation_failure_reason(exc),
                )
                attempt_trail.append(
                    ProviderAttemptSummary(
                        provider=provider.name,
                        model=provider.model,
                        outcome="validation_rejected",
                        error_category="validation_rejected",
                        failure_reason=_validation_failure_reason(exc),
                        request_attempts=getattr(
                            provider, "_explanation_http_attempts", []
                        ),
                        latency_ms=latency_ms,
                    )
                )
            except Exception:
                latency_ms = int((time.monotonic() - started) * 1000)
                if primary_error_category is None:
                    primary_error_category = "upstream_error"
                    primary_error_message = "Unexpected provider execution failure."
                TELEMETRY_REGISTRY.record_failure(
                    provider.name,
                    "upstream_error",
                    latency_ms,
                    trigger_cooldown=True,
                    failure_reason="unexpected_provider_error",
                )
                attempt_trail.append(
                    ProviderAttemptSummary(
                        provider=provider.name,
                        model=provider.model,
                        outcome="upstream_error",
                        error_category="upstream_error",
                        failure_reason="unexpected_provider_error",
                        request_attempts=getattr(
                            provider, "_explanation_http_attempts", []
                        ),
                        latency_ms=latency_ms,
                    )
                )

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "message": "Unable to generate report explanation right now. Please retry shortly.",
                "primary_error_category": primary_error_category or "unavailable",
                "primary_error": primary_error_message or "No configured provider succeeded.",
                "attempt_trail": [a.model_dump() for a in attempt_trail],
            },
        )


def _map_error_to_outcome(category: str) -> str:
    allowed = {
        "auth_error",
        "rate_limit",
        "quota_exhausted",
        "payload_too_large",
        "timeout",
        "network_error",
        "bad_request",
        "malformed_response",
        "validation_rejected",
    }
    return category if category in allowed else "upstream_error"
