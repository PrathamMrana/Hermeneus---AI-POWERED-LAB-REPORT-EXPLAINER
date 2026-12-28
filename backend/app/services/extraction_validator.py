"""Validation layer checking field completeness, format plausibility, and post-reconciliation status."""

from dataclasses import dataclass
import re
from app.schemas.report import ExtractionConfidence, ExtractionStatus, ParameterRecord
from app.services.clinical_value_parser import (
    is_plausible_range,
    is_plausible_result_value,
    is_qualitative_result,
    is_strict_interval_range,
)
from app.services.extraction_models import CandidateRecord
from app.services.medical_knowledge import resolve_specimen_context
from app.services.metadata_classifier import (
    classify_metadata_key,
    looks_like_date_or_id_value,
)
from app.services.record_reconciler import reconcile_records

_MISSING_WARNING_MESSAGES: dict[str, str] = {
    "pending": "Observed value is marked pending in the report.",
    "not_provided": "Observed value is marked not provided in the report.",
    "unavailable": "Observed value is marked unavailable in the report.",
    "placeholder": "Observed value is a blank template placeholder in the report.",
    "not_applicable": "Observed value is marked N/A in the report.",
    "blank": "Observed value is missing in the report.",
}

_COMPLETENESS_WARNING_SET = set(_MISSING_WARNING_MESSAGES.values()) | {
    "Unit not provided in the report.",
    "Laboratory reference range not provided in the report.",
}


@dataclass(slots=True)
class ValidationSummary:
    records: list[ParameterRecord]
    warnings: list[str]
    complete_count: int
    partial_count: int
    ambiguous_count: int
    failed_count: int


def _evaluate_candidate_validation(cand: CandidateRecord) -> None:
    """Validate field formats, missingness, and final extraction status without losing prior ambiguity/failures."""
    name = cand.parameter.strip()
    non_completeness_warnings = [
        w for w in cand.validation_warnings if w not in _COMPLETENESS_WARNING_SET
    ]
    record_warnings = list(non_completeness_warnings)

    has_conflict_or_format_issue = (
        cand.extraction_status == "ambiguous"
        or cand.extraction_status == "failed"
    )

    status: ExtractionStatus = cand.extraction_status
    confidence: ExtractionConfidence = cand.confidence

    # 1. Validate alphabetic parameter name
    if not re.search(r"[A-Za-z]", name):
        status = "failed" if cand.value is None else "ambiguous"
        confidence = "low"
        cand.field_confidence.parameter = "low"
        msg = "Parameter name contains no alphabetic characters."
        if msg not in record_warnings:
            record_warnings.append(msg)
        has_conflict_or_format_issue = True

    # 2. Validate observed value & missing-reason distinction
    missing_val = cand.value is None
    if missing_val:
        missing_msg = _MISSING_WARNING_MESSAGES.get(
            cand.missing_reason or "blank",
            "Observed value is missing in the report.",
        )
        record_warnings.append(missing_msg)
        if cand.unit is None and cand.reference_range is None and cand.result_flag is None:
            status = "failed"
            confidence = "low"
        elif status == "complete":
            status = "partial"
            if confidence == "high":
                confidence = "medium"
    else:
        if looks_like_date_or_id_value(cand.value):
            status = "ambiguous"
            confidence = "low"
            cand.field_confidence.value = "low"
            msg = "Value resembles a date or identifier rather than a laboratory result."
            if msg not in record_warnings:
                record_warnings.append(msg)
            has_conflict_or_format_issue = True
        elif not is_plausible_result_value(cand.value):
            status = "ambiguous"
            confidence = "low"
            cand.field_confidence.value = "low"
            msg = "Observed value format could not be confirmed; raw source text retained."
            if msg not in record_warnings:
                record_warnings.append(msg)
            has_conflict_or_format_issue = True

    # 3. Validate unit (qualitative results naturally have no unit)
    missing_unit = cand.unit is None and cand.value is not None and not is_qualitative_result(cand.value)
    if missing_unit:
        record_warnings.append("Unit not provided in the report.")
        if status == "complete":
            status = "partial"
            if confidence == "high":
                confidence = "medium"

    # 4. Validate reference range
    missing_range = cand.reference_range is None
    if missing_range:
        record_warnings.append("Laboratory reference range not provided in the report.")
        if status == "complete":
            status = "partial"
            if confidence == "high":
                confidence = "medium"
    elif not is_plausible_range(cand.reference_range) or len(cand.reference_range) > 160:
        status = "ambiguous"
        confidence = "low"
        cand.field_confidence.reference_range = "low"
        msg = "Reference range format appears unusual or uncertain; retained raw text."
        if msg not in record_warnings:
            record_warnings.append(msg)
        has_conflict_or_format_issue = True

    # 5. Suspicious identical value & range string
    if (
        cand.value is not None
        and cand.reference_range is not None
        and cand.value.strip() == cand.reference_range.strip()
        and not is_qualitative_result(cand.value)
        and not is_strict_interval_range(cand.value)
    ):
        status = "ambiguous"
        confidence = "low"
        cand.field_confidence.value = "low"
        cand.field_confidence.reference_range = "low"
        msg = "Observed value matches reference range text identically; verify column alignment."
        if msg not in record_warnings:
            record_warnings.append(msg)
        has_conflict_or_format_issue = True

    # Re-upgrade merged complementary records when all fields are now present & valid
    if (
        not has_conflict_or_format_issue
        and not missing_val
        and not missing_unit
        and not missing_range
        and not record_warnings
    ):
        status = "complete"
        if confidence == "low":
            confidence = "medium"

    cand.extraction_status = status
    cand.confidence = confidence
    cand.validation_warnings = record_warnings


def filter_and_validate_candidates(
    candidates: list[CandidateRecord],
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
) -> list[CandidateRecord]:
    """Reject late-caught metadata rows and validate per-field format and completeness."""
    validated: list[CandidateRecord] = []

    for cand in candidates:
        name = cand.parameter.strip()
        if not name:
            continue

        meta_key = classify_metadata_key(name)
        if meta_key is not None:
            if cand.value:
                metadata_fields.setdefault(meta_key, cand.value)
                raw_metadata_entries.append(f"{name}: {cand.value}")
            continue

        _evaluate_candidate_validation(cand)
        validated.append(cand)

    return validated


def finalize_validated_records(
    reconciled_candidates: list[CandidateRecord],
    warnings: list[str],
    extracted_text: str,
    has_structured_sections: bool = False,
    metadata_fields: dict[str, str] | None = None,
) -> ValidationSummary:
    """Re-evaluate post-merge statuses and convert candidates into ParameterRecords with summary counts."""
    doc_warnings = list(warnings)
    report_specimen = (metadata_fields or {}).get("specimen")

    for cand in reconciled_candidates:
        _evaluate_candidate_validation(cand)

    if not extracted_text.strip():
        doc_warnings.append(
            "The uploaded document contains no readable paragraph, header, footer, or table text."
        )
    elif not reconciled_candidates and not has_structured_sections:
        doc_warnings.append(
            "Document text was extracted, but no structured laboratory parameter records were identified. Full extracted text is preserved."
        )

    final_records = [
        ParameterRecord(
            parameter=c.parameter,
            normalized_parameter=c.normalized_parameter,
            value=c.value,
            unit=c.unit,
            reference_range=c.reference_range,
            result_flag=c.result_flag,
            remarks=c.remarks,
            section_context=c.section_context,
            specimen_context=resolve_specimen_context(
                c.parameter,
                unit=c.unit,
                remarks=c.remarks,
                section_context=c.section_context,
                report_specimen=report_specimen,
            ),
            source_type=c.source_type,
            source_location=c.source_location,
            extraction_status=c.extraction_status,
            confidence=c.confidence,
            field_confidence=c.field_confidence,
            validation_warnings=c.validation_warnings,
            raw_text=c.raw_text,
        )
        for c in reconciled_candidates
    ]

    complete_count = sum(1 for r in final_records if r.extraction_status == "complete")
    partial_count = sum(1 for r in final_records if r.extraction_status == "partial")
    ambiguous_count = sum(1 for r in final_records if r.extraction_status == "ambiguous")
    failed_count = sum(1 for r in final_records if r.extraction_status == "failed")

    missing_value_count = sum(1 for r in final_records if r.value is None)
    if missing_value_count > 0:
        doc_warnings.append(
            f"{missing_value_count} parameter record(s) have blank, pending, or missing observed values in the source document (preserved as null without fabrication)."
        )
    if ambiguous_count > 0:
        doc_warnings.append(
            f"{ambiguous_count} parameter record(s) marked as ambiguous due to uncertain layout or conflicting duplicates."
        )
    if failed_count > 0:
        doc_warnings.append(
            f"{failed_count} parameter record(s) could not be extracted cleanly and were marked failed."
        )

    return ValidationSummary(
        records=final_records,
        warnings=doc_warnings,
        complete_count=complete_count,
        partial_count=partial_count,
        ambiguous_count=ambiguous_count,
        failed_count=failed_count,
    )


def validate_and_finalize_records(
    candidates: list[CandidateRecord],
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
    global_warnings: list[str],
    extracted_text: str,
    has_structured_sections: bool = False,
) -> ValidationSummary:
    """Validate candidates, reconcile cross-source duplicates/conflicts, and compute summary counts."""
    validated = filter_and_validate_candidates(
        candidates=candidates,
        metadata_fields=metadata_fields,
        raw_metadata_entries=raw_metadata_entries,
    )
    reconciled = reconcile_records(validated)
    combined_warnings = list(global_warnings)
    for w in reconciled.warnings:
        if w not in combined_warnings:
            combined_warnings.append(w)

    return finalize_validated_records(
        reconciled_candidates=reconciled.candidates,
        warnings=combined_warnings,
        extracted_text=extracted_text,
        has_structured_sections=has_structured_sections,
        metadata_fields=metadata_fields,
    )
