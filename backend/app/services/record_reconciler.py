"""Cross-strategy record reconciliation: deduplication, complementary merging, and conflict preservation."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re
from app.schemas.report import ParameterSourceType
from app.services.extraction_models import CandidateRecord
from app.services.text_normalizer import canonicalize_unit_for_compare, normalize_inline_text

_SOURCE_PRIORITY: dict[ParameterSourceType, int] = {
    "table": 6,
    "nested_table": 5,
    "multiline_paragraph": 4,
    "textbox": 3,
    "paragraph": 2,
    "sentence": 1,
}

_PLAIN_NUM_RE = re.compile(r"^[-+]?\d+(?:\.\d+)?$")
_NUMERIC_INTERVAL_RE = re.compile(
    r"^\s*([-+]?\d+(?:\.\d+)?)\s*(?:[-–—]|\bto\b)\s*([-+]?\d+(?:\.\d+)?)\s*$",
    re.I,
)


@dataclass(slots=True)
class ReconciliationResult:
    candidates: list[CandidateRecord]
    warnings: list[str]


def _canonical_param_key(cand: CandidateRecord) -> str:
    base = cand.normalized_parameter or cand.parameter
    return " ".join(base.lower().split())


def _canonical_value_for_compare(val: str | None) -> str:
    if val is None:
        return ""
    return normalize_inline_text(val).lower().replace(",", "")


def _values_compatible(a: str | None, b: str | None) -> bool:
    if a is None or b is None:
        return True
    norm_a = _canonical_value_for_compare(a)
    norm_b = _canonical_value_for_compare(b)
    if norm_a == norm_b:
        return True
    # Reconcile numerically identical decimal notation (e.g., "14.0" vs "14") when neither uses < / > operators
    if _PLAIN_NUM_RE.match(norm_a) and _PLAIN_NUM_RE.match(norm_b):
        return float(norm_a) == float(norm_b)
    interval_a = _NUMERIC_INTERVAL_RE.fullmatch(norm_a)
    interval_b = _NUMERIC_INTERVAL_RE.fullmatch(norm_b)
    if interval_a and interval_b:
        try:
            return (
                Decimal(interval_a.group(1)) == Decimal(interval_b.group(1))
                and Decimal(interval_a.group(2)) == Decimal(interval_b.group(2))
            )
        except InvalidOperation:
            return False
    return False


def _units_compatible(a: str | None, b: str | None) -> bool:
    if a is None or b is None:
        return True
    return canonicalize_unit_for_compare(a) == canonicalize_unit_for_compare(b)


def _ranges_compatible(a: str | None, b: str | None) -> bool:
    if a is None or b is None:
        return True
    norm_a = re.sub(r"\bto\b", "-", normalize_inline_text(a).lower())
    norm_b = re.sub(r"\bto\b", "-", normalize_inline_text(b).lower())
    norm_a = norm_a.replace("–", "-").replace("—", "-").replace(" ", "")
    norm_b = norm_b.replace("–", "-").replace("—", "-").replace(" ", "")
    return norm_a == norm_b


def _flags_compatible(a: str | None, b: str | None) -> bool:
    if a is None or b is None:
        return True
    return normalize_inline_text(a).lower() == normalize_inline_text(b).lower()


def _completeness_score(cand: CandidateRecord) -> tuple[int, int, int]:
    populated = sum(
        1
        for field_val in (cand.value, cand.unit, cand.reference_range, cand.result_flag)
        if field_val is not None
    )
    precision_len = len(cand.value) if cand.value is not None else 0
    priority = _SOURCE_PRIORITY.get(cand.source_type, 0)
    return (populated, priority, precision_len)


def _merge_complementary_fields(primary: CandidateRecord, secondary: CandidateRecord) -> None:
    """Fill missing non-conflicting fields on primary from secondary without overwriting."""
    if primary.value is None and secondary.value is not None:
        primary.value = secondary.value
        primary.field_confidence.value = secondary.field_confidence.value
        primary.missing_reason = None
    if primary.unit is None and secondary.unit is not None:
        primary.unit = secondary.unit
        primary.field_confidence.unit = secondary.field_confidence.unit
    if primary.reference_range is None and secondary.reference_range is not None:
        primary.reference_range = secondary.reference_range
        primary.field_confidence.reference_range = secondary.field_confidence.reference_range
    if primary.result_flag is None and secondary.result_flag is not None:
        primary.result_flag = secondary.result_flag
        primary.field_confidence.result_flag = secondary.field_confidence.result_flag
    if primary.remarks is None and secondary.remarks is not None:
        primary.remarks = secondary.remarks
    if primary.section_context is None and secondary.section_context is not None:
        primary.section_context = secondary.section_context


def _sections_compatible(a: str | None, b: str | None) -> bool:
    """Keep records from explicitly distinct panel/specimen contexts (e.g. Urinalysis vs Biochemistry) separate."""
    if not a or not b:
        return True
    norm_a = normalize_inline_text(a).lower().rstrip(":")
    norm_b = normalize_inline_text(b).lower().rstrip(":")
    return norm_a == norm_b


def _describe_conflict(a: CandidateRecord, b: CandidateRecord) -> str:
    dims: list[str] = []
    if not _values_compatible(a.value, b.value):
        dims.append("values")
    if not _units_compatible(a.unit, b.unit):
        dims.append("units")
    if not _ranges_compatible(a.reference_range, b.reference_range):
        dims.append("reference ranges")
    if not _flags_compatible(a.result_flag, b.result_flag):
        dims.append("result flags")
    dim_text = ", ".join(dims) if dims else "values or units"
    return (
        f"Conflicting {dim_text} detected for '{b.parameter}' across sources; both retained without guessing."
    )


def reconcile_records(candidates: list[CandidateRecord]) -> ReconciliationResult:
    """
    Reconcile candidate records across extraction strategies.

    - Consolidates identical or non-conflicting complementary duplicates, keeping the richer/higher-priority source.
    - Preserves records from distinct explicit section/panel contexts without false conflicts.
    - Preserves conflicting duplicates side-by-side and flags all conflicting copies ambiguous without guessing.
    """
    reconciled: list[CandidateRecord] = []
    warnings: list[str] = []
    seen_by_param: dict[str, list[CandidateRecord]] = {}

    for cand in candidates:
        key = _canonical_param_key(cand)
        if key not in seen_by_param:
            seen_by_param[key] = [cand]
            reconciled.append(cand)
            continue

        all_bucket = seen_by_param[key]
        prior_records = [
            prev
            for prev in all_bucket
            if _sections_compatible(prev.section_context, cand.section_context)
        ]
        if not prior_records:
            all_bucket.append(cand)
            reconciled.append(cand)
            continue

        matched_target: CandidateRecord | None = None
        for existing in prior_records:
            if (
                _values_compatible(existing.value, cand.value)
                and _units_compatible(existing.unit, cand.unit)
                and _ranges_compatible(existing.reference_range, cand.reference_range)
                and _flags_compatible(existing.result_flag, cand.result_flag)
            ):
                matched_target = existing
                break

        if matched_target is not None:
            if _completeness_score(cand) > _completeness_score(matched_target):
                _merge_complementary_fields(cand, matched_target)
                if matched_target.extraction_status == "ambiguous":
                    cand.extraction_status = "ambiguous"
                    cand.confidence = "low"
                for w in matched_target.validation_warnings:
                    if w not in cand.validation_warnings:
                        cand.validation_warnings.append(w)
                reconciled[reconciled.index(matched_target)] = cand
                all_bucket[all_bucket.index(matched_target)] = cand
                msg = (
                    f"Duplicate entry for '{cand.parameter}' ({matched_target.source_location.location_label}) "
                    f"reconciled with {cand.source_location.location_label}."
                )
            else:
                _merge_complementary_fields(matched_target, cand)
                msg = (
                    f"Duplicate entry for '{cand.parameter}' ({cand.source_location.location_label}) "
                    f"reconciled with {matched_target.source_location.location_label}."
                )
            if msg not in warnings:
                warnings.append(msg)
            continue

        # Conflicting duplicate for the same canonical parameter: preserve BOTH and flag ambiguous
        conflict_msg = _describe_conflict(prior_records[0], cand)
        if conflict_msg not in warnings:
            warnings.append(conflict_msg)

        for prev in prior_records:
            prev.extraction_status = "ambiguous"
            prev.confidence = "low"
            if prev.field_confidence.value is not None and not _values_compatible(prev.value, cand.value):
                prev.field_confidence.value = "low"
            if prev.field_confidence.unit is not None and not _units_compatible(prev.unit, cand.unit):
                prev.field_confidence.unit = "low"
            if prev.field_confidence.reference_range is not None and not _ranges_compatible(prev.reference_range, cand.reference_range):
                prev.field_confidence.reference_range = "low"
            if conflict_msg not in prev.validation_warnings:
                prev.validation_warnings.append(conflict_msg)

        cand.extraction_status = "ambiguous"
        cand.confidence = "low"
        if cand.field_confidence.value is not None and any(
            not _values_compatible(prev.value, cand.value) for prev in prior_records
        ):
            cand.field_confidence.value = "low"
        if cand.field_confidence.unit is not None and any(
            not _units_compatible(prev.unit, cand.unit) for prev in prior_records
        ):
            cand.field_confidence.unit = "low"
        cand.validation_warnings.append(conflict_msg)
        all_bucket.append(cand)
        reconciled.append(cand)

    return ReconciliationResult(candidates=reconciled, warnings=warnings)
