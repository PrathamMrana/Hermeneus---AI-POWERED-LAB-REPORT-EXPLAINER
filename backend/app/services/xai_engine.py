"""Deterministic Layer-1 Explainable AI (XAI) evidence, range comparison, and traceability engine."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

from app.schemas.explanation import (
    CalculationBreakdown,
    DeterministicParameterXAI,
    DeterministicReportOverviewXAI,
    EvidenceItem,
    ExplanationStatus,
    OverviewFindingReason,
    ParameterGroupSummary,
    RangeIndicator,
    ReasoningTrace,
    RelatedParameterSummary,
)
from app.schemas.report import ParameterRecord, ReportExtractionResponse
from app.services.clinical_value_parser import (
    UNIT_PATTERN,
    is_qualitative_result,
    looks_like_unit_token,
)
from app.services.text_normalizer import canonicalize_unit_for_compare

_TWO_SIDED_RE = re.compile(
    r"([-+]?\d[\d,]*(?:\.\d+)?)\s*(?:[-–—]|to)\s*([-+]?\d[\d,]*(?:\.\d+)?)",
    re.I,
)
_UPPER_BOUND_RE = re.compile(
    r"^\s*(?:(<|<=|≤)|(?:less\s+than|up\s+to|below))\s*([-+]?\d[\d,]*(?:\.\d+)?)",
    re.I,
)
_LOWER_BOUND_RE = re.compile(
    r"^\s*(?:(>|>=|≥)|(?:greater\s+than|more\s+than|above|at\s+least))\s*([-+]?\d[\d,]*(?:\.\d+)?)",
    re.I,
)
_REFERENCE_PREFIX_RE = re.compile(
    r"^\s*(?:reference(?:\s*(?:range|interval|values?|limits?))?|normal\s*(?:range|limits?|values?)|ref\.?\s*(?:range|interval))\s*[:=]\s*",
    re.I,
)
_LABELED_THRESHOLD_RE = re.compile(
    r"^\s*(?:desirable|optimal|target|goal|borderline|high|low)\s*:",
    re.I,
)
_STRATIFIED_REFERENCE_RE = re.compile(
    r"\b(?:male|female|men|women|adult|adults|child|children|pediatric|paediatric|pregnan\w*|trimester|age\s+\d)",
    re.I,
)

# Concise domain-neutral biological purpose descriptions for deterministic fallback & enrichment.
_BIOLOGICAL_MEASURES: list[tuple[re.Pattern[str], str, str]] = [
    (
        re.compile(
            r"\b(?:urine\s+(?:wbc|white\s+blood\s+cells?|leukocytes?|pus\s+cells?)|wbc\s*/\s*pus\s+cells?|pus\s+cells?)\b",
            re.I,
        ),
        "Records white blood cells or pus cells observed in a urine microscopy specimen.",
        "Reviewed as one part of urinalysis; the finding alone does not establish a urinary infection or its cause.",
    ),
    (
        re.compile(r"\b(?:haemoglobin|hemoglobin|\bhb\b)", re.I),
        "Measures the oxygen-carrying protein inside red blood cells that delivers oxygen from the lungs to tissues.",
        "Laboratories measure hemoglobin to evaluate oxygen-transport capacity alongside other red-cell indices.",
    ),
    (
        re.compile(r"\b(?:rbc|red\s+blood\s+cell)", re.I),
        "Counts the total number of red blood cells per volume of blood responsible for oxygen delivery.",
        "Measured with hemoglobin and hematocrit to characterize red blood cell quantity and concentration.",
    ),
    (
        re.compile(r"\b(?:wbc|leukocyte|tlc|white\s+blood)", re.I),
        "Counts white blood cells, the primary circulating cells involved in immune defense.",
        "Checked routinely to review immune cell counts alongside differential cell percentages.",
    ),
    (
        re.compile(r"\b(?:platelets?|plt)\b", re.I),
        "Counts blood platelets, cell fragments that help form clots and control bleeding.",
        "Evaluated in complete blood counts to inspect baseline clotting-cell numbers.",
    ),
    (
        re.compile(r"\b(?:hct|haematocrit|hematocrit|pcv)\b", re.I),
        "Measures the percentage of total blood volume occupied by red blood cells.",
        "Used alongside hemoglobin and RBC count to describe red-cell mass.",
    ),
    (
        re.compile(r"\bmcv\b|\bmean\s+corpuscular\s+volume\b", re.I),
        "Measures the average physical volume (size) of individual red blood cells.",
        "Helps classify red-cell size patterns when interpreted with hemoglobin and MCHC.",
    ),
    (
        re.compile(r"\bmchc?\b|\bmean\s+corpuscular\s+h", re.I),
        "Estimates the average amount or concentration of hemoglobin carried inside each red blood cell.",
        "Interpreted alongside MCV and hemoglobin as part of standard red-cell indices.",
    ),
    (
        re.compile(r"\brdw\b", re.I),
        "Quantifies variation in red blood cell sizes across the circulating sample.",
        "Reviewed alongside MCV to indicate whether red blood cells are uniform or varied in size.",
    ),
    (
        re.compile(r"\b(?:neutrophil|lymphocyte|monocyte|eosinophil|basophil)s?\b", re.I),
        "Measures the proportion or absolute count of a specific white blood cell subtype.",
        "Differential counts show how total white blood cells are distributed across immune lineages.",
    ),
    (
        re.compile(r"\b(?:alt|sgpt|ast|sgot|alkaline\s+phosphatase|alp|ggt)\b", re.I),
        "Measures cellular enzyme activity commonly assessed in liver, biliary, and tissue panels.",
        "Checked alongside bilirubin and serum proteins to review hepatobiliary enzyme patterns.",
    ),
    (
        re.compile(r"\bbilirubin\b", re.I),
        "Measures a yellow pigment produced from normal red-cell turnover and processed by the liver and bile ducts.",
        "Evaluated alongside liver enzymes and albumin to review pigment clearance.",
    ),
    (
        re.compile(r"\b(?:albumin|globulin|total\s+protein|a:g)\b", re.I),
        "Measures circulating blood proteins that maintain fluid balance, nutrient transport, and immune proteins.",
        "Checked in metabolic and liver panels to reflect overall protein balance.",
    ),
    (
        re.compile(r"\b(?:glucose|hba1c|glycated\s+h|eag)\b", re.I),
        "Measures blood sugar concentration or average red-cell glucose exposure over preceding weeks.",
        "Used in metabolic panels to check baseline carbohydrate regulation.",
    ),
    (
        re.compile(r"\b(?:creatinine|urea|bun|egfr|uric\s+acid)\b", re.I),
        "Measures metabolic waste markers or estimated filtration rate used to assess kidney clearance.",
        "Evaluated together to track filtration and nitrogen waste handling.",
    ),
    (
        re.compile(r"\b(?:sodium|potassium|chloride|bicarbonate|calcium)\b", re.I),
        "Measures dissolved mineral electrolytes that support fluid balance, nerve signaling, and muscle function.",
        "Checked routinely in renal and metabolic panels for electrolyte homeostasis.",
    ),
    (
        re.compile(r"\b(?:cholesterol|triglyceride|hdl|ldl|vldl)\b", re.I),
        "Measures circulating blood lipids and lipoprotein carriers.",
        "Assessed together in a lipid profile to characterize fat transport particles.",
    ),
    (
        re.compile(r"\b(?:tsh|t3|t4|thyroid|triiodothyronine|thyroxine)\b", re.I),
        "Measures regulatory or active hormones along the pituitary-thyroid metabolic axis.",
        "Checked together to evaluate thyroid hormone signaling and metabolic pace.",
    ),
    (
        re.compile(r"\b(?:prothrombin|\bpt\b|\binr\b|aptt|ptt|d[- ]?dimer|fibrinogen)\b", re.I),
        "Measures blood coagulation cascade timing, clotting-protein levels, or fibrin clot breakdown.",
        "Assessed to evaluate blood-clotting pathways, bleeding tendencies, or anticoagulant monitoring alongside platelet count.",
    ),
    (
        re.compile(r"\b(?:mpv|mean\s+platelet\s+volume|pdw|platelet\s+distribution|plateletcrit)\b", re.I),
        "Measures average platelet size or size variability among circulating blood platelets.",
        "Evaluated alongside total platelet count to review platelet production and turnover.",
    ),
    (
        re.compile(r"\b(?:hba1c|glycated\s+h|glycosylated\s+h|a1c|eag)\b", re.I),
        "Measures the percentage of hemoglobin attached to glucose, reflecting average blood sugar over about two to three months.",
        "Used alongside fasting or random blood glucose to assess longer-term glucose trends.",
    ),
    (
        re.compile(r"\b(?:vitamin\s+b[- ]?12|\bb[- ]?12\b|cobalamin|folate|folic|vitamin\s*d|25[- ]?oh|ferritin|iron|tibc|uibc|transferrin|crp|c[- ]?reactive|hs[- ]?crp|esr)\b", re.I),
        "Measures a nutrient store, iron marker, vitamin level, or general systemic inflammation indicator.",
        "Reviewed alongside complete blood count, red-cell indices, and clinical context.",
    ),
    (
        re.compile(r"\b(?:specific\s+gravity|ph|colour|color|appearance|protein|ketone|nitrite|leukocyte\s+esterase|pus|cast|crystal|bacteria|yeast|epithelial|urobilinogen)\b", re.I),
        "Records a physical, chemical, or microscopic characteristic observed in a urine or body-fluid specimen.",
        "Evaluated as part of urinalysis alongside microscopy and any culture findings.",
    ),
]

# Panel groupings used only to link co-occurring parameters actually present in the report.
_RELATED_GROUP_RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "Urinalysis & Microscopy",
        re.compile(
            r"\b(?:urine\s+(?:wbc|white\s+blood|leukocyte|pus\s+cell|bilirubin|protein|glucose|blood|rbc|ph|ketone)|"
            r"wbc\s*/\s*pus\s+cells?|pus\s+cells?|bilirubinuria|proteinuria|hematuria|"
            r"specific\s+gravity|urobilinogen|nitrite|leukocyte\s+esterase|cast|crystal|epithelial)\b",
            re.I,
        ),
    ),
    (
        "Red Blood Cell & Hemoglobin Indices",
        re.compile(r"\b(?:haemoglobin|hemoglobin|\bhb\b|\bhgb\b|rbc|red\s+blood|hct|haematocrit|hematocrit|pcv|mcv|mchc?|rdw)\b", re.I),
    ),
    (
        "White Blood Cell & Differential",
        re.compile(r"\b(?:wbc|tlc|leukocyte|white\s+blood|neutrophil|lymphocyte|monocyte|eosinophil|basophil|\banc\b|\balc\b)\b", re.I),
    ),
    (
        "Platelet Indices",
        re.compile(r"\b(?:platelets?|plt|mpv|pdw|pct|plateletcrit)\b", re.I),
    ),
    (
        "Coagulation Profile",
        re.compile(r"\b(?:prothrombin|\bpt\b|\binr\b|aptt|ptt|d[- ]?dimer|fibrinogen)\b", re.I),
    ),
    (
        "Iron Studies",
        re.compile(r"\b(?:ferritin|serum\s+iron|serum\s+fe|\biron\b|tibc|uibc|transferrin)\b", re.I),
    ),
    (
        "Inflammation Markers",
        re.compile(r"\b(?:crp|c[- ]?reactive|hs[- ]?crp|esr|erythrocyte\s+sedimentation|procalcitonin)\b", re.I),
    ),
    (
        "Vitamins & Micronutrients",
        re.compile(r"\b(?:vitamin\s*d|vit\.?\s*d|25[- ]?oh|vitamin\s*b[- ]?12|\bb[- ]?12\b|cobalamin|folate|folic)\b", re.I),
    ),
    (
        "Liver Function & Proteins",
        re.compile(r"\b(?:bilirubin|tbil|dbil|ibil|ast|sgot|alt|sgpt|alp|alkaline\s+phosphatase|ggt|albumin|globulin|total\s+protein|a:g)\b", re.I),
    ),
    (
        "Renal & Electrolytes",
        re.compile(r"\b(?:creatinine|urea|bun|egfr|uric\s+acid|sodium|potassium|chloride|bicarbonate|calcium)\b", re.I),
    ),
    (
        "Glucose & Metabolic Markers",
        re.compile(r"\b(?:glucose|hba1c|glycated|eag|cholesterol|triglyceride|\btg\b|hdl|ldl|vldl)\b", re.I),
    ),
    (
        "Thyroid Panel",
        re.compile(r"\b(?:tsh|free\s*t[34]|ft[34]|\bt3\b|\bt4\b|thyroid|triiodothyronine|thyroxine)\b", re.I),
    ),
    (
        "Urinalysis & Microscopy",
        re.compile(r"\b(?:ketone|bacteria|yeast|urine)\b", re.I),
    ),
]


@dataclass(frozen=True)
class ParsedReferenceInterval:
    kind: str  # two_sided | upper_bound | lower_bound | qualitative | unavailable | unparsed
    lower: Decimal | None = None
    upper: Decimal | None = None
    lower_inclusive: bool = True
    upper_inclusive: bool = True
    raw_lower: str | None = None
    raw_upper: str | None = None


def _to_decimal(text: str | None) -> tuple[Decimal | None, str | None]:
    if text is None:
        return None, None
    cleaned = text.strip().replace(",", "")
    if not re.fullmatch(r"[-+]?\d+(?:\.\d+)?", cleaned):
        return None, None
    try:
        return Decimal(cleaned), text.strip()
    except InvalidOperation:
        return None, None


def _fmt_num(val: Decimal | float) -> str:
    if isinstance(val, Decimal):
        normalized = val.normalize()
        # Avoid scientific notation like 1E+2 from Decimal.normalize()
        s = format(normalized, "f")
        if "." in s:
            s = s.rstrip("0").rstrip(".")
        return s or "0"
    return f"{val:.4f}".rstrip("0").rstrip(".") or "0"


def parse_reference_interval(ref_text: str | None) -> ParsedReferenceInterval:
    """Parse a printed laboratory reference interval into numeric bounds or qualitative metadata."""
    if not ref_text or not ref_text.strip():
        return ParsedReferenceInterval(kind="unavailable")
    text = ref_text.strip()

    if _LABELED_THRESHOLD_RE.search(text) or _STRATIFIED_REFERENCE_RE.search(text):
        return ParsedReferenceInterval(kind="unparsed")

    text = _REFERENCE_PREFIX_RE.sub("", text)
    two_sided_matches = list(_TWO_SIDED_RE.finditer(text))
    comparison_count = len(
        re.findall(r"(?:<=|>=|<|>|≤|≥)\s*[-+]?\s*\d", text)
    )
    if len(two_sided_matches) > 1 or (
        re.search(r"[|;]", text)
        and len(two_sided_matches) + comparison_count > 1
    ):
        return ParsedReferenceInterval(kind="unparsed")

    m_two = two_sided_matches[0] if two_sided_matches else None
    if m_two:
        low_d, raw_low = _to_decimal(m_two.group(1))
        high_d, raw_high = _to_decimal(m_two.group(2))
        if low_d is not None and high_d is not None and high_d >= low_d:
            return ParsedReferenceInterval(
                kind="two_sided",
                lower=low_d,
                upper=high_d,
                raw_lower=raw_low,
                raw_upper=raw_high,
            )

    m_up = _UPPER_BOUND_RE.search(text)
    if m_up:
        op = (m_up.group(1) or "<").strip()
        high_d, raw_high = _to_decimal(m_up.group(2))
        if high_d is not None:
            return ParsedReferenceInterval(
                kind="upper_bound",
                upper=high_d,
                upper_inclusive=op in {"<=", "≤"} or "up to" in text.lower(),
                raw_upper=raw_high,
            )

    m_low = _LOWER_BOUND_RE.search(text)
    if m_low:
        op = (m_low.group(1) or ">").strip()
        low_d, raw_low = _to_decimal(m_low.group(2))
        if low_d is not None:
            return ParsedReferenceInterval(
                kind="lower_bound",
                lower=low_d,
                lower_inclusive=op in {">=", "≥"} or "at least" in text.lower(),
                raw_lower=raw_low,
            )

    if re.search(r"[A-Za-z]", text):
        return ParsedReferenceInterval(kind="qualitative")
    return ParsedReferenceInterval(kind="unparsed")


def _extract_reference_unit(ref_text: str | None) -> str | None:
    if not ref_text:
        return None
    text = _REFERENCE_PREFIX_RE.sub("", ref_text.strip())
    match = (
        _TWO_SIDED_RE.search(text)
        or _UPPER_BOUND_RE.search(text)
        or _LOWER_BOUND_RE.search(text)
    )
    if match is None:
        return None
    suffix = text[match.end() :].lstrip()
    unit_match = re.match(rf"({UNIT_PATTERN})", suffix, re.I)
    if unit_match is None:
        return None
    unit = unit_match.group(1).strip()
    return unit if looks_like_unit_token(unit) else None


def _parse_observed_numeric_range(
    value: str | None,
) -> tuple[Decimal, Decimal] | None:
    if not value:
        return None
    match = _TWO_SIDED_RE.fullmatch(value.strip())
    if match is None:
        return None
    lower, _ = _to_decimal(match.group(1))
    upper, _ = _to_decimal(match.group(2))
    if lower is None or upper is None or upper < lower:
        return None
    return lower, upper


def lookup_educational_purpose(parameter_name: str) -> tuple[str, str]:
    """Return domain-neutral biological description and laboratory purpose for a parameter."""
    for pattern, measures, why_checked in _BIOLOGICAL_MEASURES:
        if pattern.search(parameter_name):
            return measures, why_checked
    return (
        f"Reports the laboratory measurement or specimen observation for '{parameter_name}'.",
        "Measured as part of the laboratory panel printed in this report and interpreted alongside reference limits and clinician context.",
    )


def _group_for_parameter(parameter_name: str) -> str | None:
    for group_name, pattern in _RELATED_GROUP_RULES:
        if pattern.search(parameter_name):
            return group_name
    return None


def _normalize_flag(flag: str | None) -> str | None:
    if not flag:
        return None
    norm = flag.strip().lower()
    if norm in {"", "-", "—", "none", "normal"} or "within" in norm:
        return None
    if norm in {"l", "low", "below"}:
        return "low"
    if norm in {"h", "high", "above"}:
        return "high"
    return "other"


def _compute_numeric_comparison(
    *,
    val: Decimal,
    raw_val_str: str,
    interval: ParsedReferenceInterval,
    unit: str | None,
) -> tuple[
    ExplanationStatus,
    str,
    CalculationBreakdown,
    RangeIndicator,
    list[str],
]:
    unit_suffix = f" {unit}" if unit else ""
    steps: list[str] = []

    if interval.kind == "two_sided" and interval.lower is not None and interval.upper is not None:
        low = interval.lower
        high = interval.upper
        low_s = interval.raw_lower or _fmt_num(low)
        high_s = interval.raw_upper or _fmt_num(high)
        span = high - low

        if val < low:
            abs_diff = low - val
            signed_diff = val - low  # negative
            abs_diff_s = _fmt_num(abs_diff)
            signed_diff_s = _fmt_num(signed_diff)
            pct_val: float | None = None
            pct_str: str | None = None
            formula = f"{low_s} - {raw_val_str} = {abs_diff_s}"
            steps.append(
                f"Observed value ({raw_val_str}{unit_suffix}) is below the lower printed reference limit ({low_s}{unit_suffix})."
            )
            steps.append(
                f"Difference from lower limit: {raw_val_str} - {low_s} = {signed_diff_s}{unit_suffix} ({abs_diff_s}{unit_suffix} below limit)."
            )
            if low != 0:
                pct = (abs_diff / abs(low)) * Decimal(100)
                pct_val = float(round(pct, 2))
                pct_str = f"{pct_val:.2f}%"
                formula = f"({low_s} - {raw_val_str}) ÷ {_fmt_num(abs(low))} × 100 = {pct_str}"
                steps.append(f"Percentage deviation below lower limit: {formula}.")
            else:
                steps.append(
                    "Percentage deviation is omitted because the printed lower reference limit is zero."
                )

            marker_pct = 8.0
            if span > 0:
                raw_pct = float(((val - low) / span) * Decimal(100))
                marker_pct = max(-18.0, min(0.0, round(raw_pct, 1)))

            return (
                "below_range",
                "Value < lower reference limit",
                CalculationBreakdown(
                    compared_boundary="lower_limit",
                    limit_value=low_s,
                    observed_value=raw_val_str,
                    difference=signed_diff_s,
                    absolute_difference=abs_diff_s,
                    percentage_deviation=pct_val,
                    percentage_deviation_label=pct_str,
                    formula=formula,
                    unit=unit,
                    step_by_step=steps,
                ),
                RangeIndicator(
                    kind="two_sided",
                    lower_limit=float(low),
                    upper_limit=float(high),
                    observed_numeric=float(val),
                    marker_position_pct=marker_pct,
                    zone="below",
                    distance_label=(
                        f"{signed_diff_s}{unit_suffix} ({pct_str} below lower limit)"
                        if pct_str
                        else f"{signed_diff_s}{unit_suffix} below lower limit"
                    ),
                ),
                steps,
            )

        if val > high:
            abs_diff = val - high
            abs_diff_s = _fmt_num(abs_diff)
            signed_diff_s = f"+{abs_diff_s}"
            pct_val = None
            pct_str = None
            formula = f"{raw_val_str} - {high_s} = {abs_diff_s}"
            steps.append(
                f"Observed value ({raw_val_str}{unit_suffix}) is above the upper printed reference limit ({high_s}{unit_suffix})."
            )
            steps.append(
                f"Difference above upper limit: {raw_val_str} - {high_s} = {signed_diff_s}{unit_suffix}."
            )
            if high != 0:
                pct = (abs_diff / abs(high)) * Decimal(100)
                pct_val = float(round(pct, 2))
                pct_str = f"{pct_val:.2f}%"
                formula = f"({raw_val_str} - {high_s}) ÷ {_fmt_num(abs(high))} × 100 = {pct_str}"
                steps.append(f"Percentage deviation above upper limit: {formula}.")
            else:
                steps.append(
                    "Percentage deviation is omitted because the printed upper reference limit is zero."
                )

            marker_pct = 112.0
            if span > 0:
                raw_pct = float(((val - low) / span) * Decimal(100))
                marker_pct = max(100.0, min(118.0, round(raw_pct, 1)))

            return (
                "above_range",
                "Value > upper reference limit",
                CalculationBreakdown(
                    compared_boundary="upper_limit",
                    limit_value=high_s,
                    observed_value=raw_val_str,
                    difference=signed_diff_s,
                    absolute_difference=abs_diff_s,
                    percentage_deviation=pct_val,
                    percentage_deviation_label=pct_str,
                    formula=formula,
                    unit=unit,
                    step_by_step=steps,
                ),
                RangeIndicator(
                    kind="two_sided",
                    lower_limit=float(low),
                    upper_limit=float(high),
                    observed_numeric=float(val),
                    marker_position_pct=marker_pct,
                    zone="above",
                    distance_label=(
                        f"{signed_diff_s}{unit_suffix} ({pct_str} above upper limit)"
                        if pct_str
                        else f"{signed_diff_s}{unit_suffix} above upper limit"
                    ),
                ),
                steps,
            )

        # Within [low, high]
        d_low = _fmt_num(val - low)
        d_high = _fmt_num(high - val)
        marker_pct = 50.0 if span == 0 else round(float(((val - low) / span) * Decimal(100)), 1)
        steps.append(
            f"Observed value ({raw_val_str}{unit_suffix}) lies within the printed reference interval ({low_s} to {high_s}{unit_suffix})."
        )
        steps.append(
            f"Margins: {d_low}{unit_suffix} above lower limit ({low_s}) and {d_high}{unit_suffix} below upper limit ({high_s})."
        )
        return (
            "within_range",
            "Lower limit ≤ value ≤ upper limit",
            CalculationBreakdown(
                compared_boundary="both_limits",
                limit_value=f"{low_s}–{high_s}",
                observed_value=raw_val_str,
                difference=None,
                absolute_difference=None,
                percentage_deviation=None,
                percentage_deviation_label=None,
                boundary_margin=f"{d_low} / {d_high}",
                boundary_margin_label=(
                    f"{d_low}{unit_suffix} above {low_s}; "
                    f"{d_high}{unit_suffix} below {high_s}"
                ),
                formula=f"{low_s} ≤ {raw_val_str} ≤ {high_s}",
                unit=unit,
                step_by_step=steps,
            ),
            RangeIndicator(
                kind="two_sided",
                lower_limit=float(low),
                upper_limit=float(high),
                observed_numeric=float(val),
                marker_position_pct=marker_pct,
                zone="within",
                distance_label=f"Within printed range ({d_low}{unit_suffix} above min, {d_high}{unit_suffix} below max)",
            ),
            steps,
        )

    if interval.kind == "upper_bound" and interval.upper is not None:
        high = interval.upper
        high_s = interval.raw_upper or _fmt_num(high)
        exceeds = val > high if interval.upper_inclusive else val >= high
        op_label = "≤" if interval.upper_inclusive else "<"
        if exceeds:
            abs_diff = val - high
            abs_diff_s = _fmt_num(abs_diff)
            pct_val = None
            pct_str = None
            formula = f"{raw_val_str} - {high_s} = {abs_diff_s}"
            steps.append(
                f"Observed value ({raw_val_str}{unit_suffix}) exceeds the printed upper threshold ({op_label} {high_s}{unit_suffix})."
            )
            steps.append(f"Difference above threshold: +{abs_diff_s}{unit_suffix}.")
            if high != 0 and abs_diff > 0:
                pct = (abs_diff / abs(high)) * Decimal(100)
                pct_val = float(round(pct, 2))
                pct_str = f"{pct_val:.2f}%"
                formula = f"({raw_val_str} - {high_s}) ÷ {_fmt_num(abs(high))} × 100 = {pct_str}"
                steps.append(f"Percentage deviation above threshold: {formula}.")
            return (
                "above_range",
                f"Value exceeds one-sided threshold ({op_label} {high_s})",
                CalculationBreakdown(
                    compared_boundary="upper_threshold",
                    limit_value=f"{op_label} {high_s}",
                    observed_value=raw_val_str,
                    difference=f"+{abs_diff_s}",
                    absolute_difference=abs_diff_s,
                    percentage_deviation=pct_val,
                    percentage_deviation_label=pct_str,
                    formula=formula,
                    unit=unit,
                    step_by_step=steps,
                ),
                RangeIndicator(
                    kind="upper_bound",
                    lower_limit=None,
                    upper_limit=float(high),
                    observed_numeric=float(val),
                    marker_position_pct=110.0,
                    zone="above",
                    distance_label=f"+{abs_diff_s}{unit_suffix} above {op_label} {high_s}"
                    + (f" ({pct_str})" if pct_str else ""),
                ),
                steps,
            )

        margin = _fmt_num(high - val)
        steps.append(
            f"Observed value ({raw_val_str}{unit_suffix}) satisfies the one-sided printed limit ({op_label} {high_s}{unit_suffix})."
        )
        steps.append(f"Margin below upper threshold: {margin}{unit_suffix}.")
        marker_pct = 50.0 if high <= 0 else max(0.0, min(95.0, round(float((val / high) * Decimal(100)), 1)))
        return (
            "within_range",
            f"Value satisfies one-sided threshold ({op_label} {high_s})",
            CalculationBreakdown(
                compared_boundary="upper_threshold",
                limit_value=f"{op_label} {high_s}",
                observed_value=raw_val_str,
                difference=None,
                absolute_difference=None,
                percentage_deviation=None,
                percentage_deviation_label=None,
                boundary_margin=margin,
                boundary_margin_label=f"{margin}{unit_suffix} below {op_label} {high_s}",
                formula=f"{high_s} - {raw_val_str} = {margin}{unit_suffix} margin ({raw_val_str} {op_label} {high_s})",
                unit=unit,
                step_by_step=steps,
            ),
            RangeIndicator(
                kind="upper_bound",
                lower_limit=None,
                upper_limit=float(high),
                observed_numeric=float(val),
                marker_position_pct=marker_pct,
                zone="within",
                distance_label=f"Within threshold ({margin}{unit_suffix} below {high_s})",
            ),
            steps,
        )

    if interval.kind == "lower_bound" and interval.lower is not None:
        low = interval.lower
        low_s = interval.raw_lower or _fmt_num(low)
        below = val < low if interval.lower_inclusive else val <= low
        op_label = "≥" if interval.lower_inclusive else ">"
        if below:
            abs_diff = low - val
            abs_diff_s = _fmt_num(abs_diff)
            pct_val = None
            pct_str = None
            formula = f"{low_s} - {raw_val_str} = {abs_diff_s}"
            steps.append(
                f"Observed value ({raw_val_str}{unit_suffix}) falls below the printed minimum limit ({op_label} {low_s}{unit_suffix})."
            )
            steps.append(f"Difference below minimum: -{abs_diff_s}{unit_suffix}.")
            if low != 0 and abs_diff > 0:
                pct = (abs_diff / abs(low)) * Decimal(100)
                pct_val = float(round(pct, 2))
                pct_str = f"{pct_val:.2f}%"
                formula = f"({low_s} - {raw_val_str}) ÷ {_fmt_num(abs(low))} × 100 = {pct_str}"
                steps.append(f"Percentage deviation below minimum: {formula}.")
            return (
                "below_range",
                f"Value below one-sided threshold ({op_label} {low_s})",
                CalculationBreakdown(
                    compared_boundary="lower_threshold",
                    limit_value=f"{op_label} {low_s}",
                    observed_value=raw_val_str,
                    difference=f"-{abs_diff_s}",
                    absolute_difference=abs_diff_s,
                    percentage_deviation=pct_val,
                    percentage_deviation_label=pct_str,
                    formula=formula,
                    unit=unit,
                    step_by_step=steps,
                ),
                RangeIndicator(
                    kind="lower_bound",
                    lower_limit=float(low),
                    upper_limit=None,
                    observed_numeric=float(val),
                    marker_position_pct=-10.0,
                    zone="below",
                    distance_label=f"-{abs_diff_s}{unit_suffix} below {op_label} {low_s}"
                    + (f" ({pct_str})" if pct_str else ""),
                ),
                steps,
            )

        margin = _fmt_num(val - low)
        steps.append(
            f"Observed value ({raw_val_str}{unit_suffix}) satisfies the one-sided printed minimum ({op_label} {low_s}{unit_suffix})."
        )
        steps.append(f"Margin above minimum threshold: {margin}{unit_suffix}.")
        return (
            "within_range",
            f"Value satisfies one-sided threshold ({op_label} {low_s})",
            CalculationBreakdown(
                compared_boundary="lower_threshold",
                limit_value=f"{op_label} {low_s}",
                observed_value=raw_val_str,
                difference=None,
                absolute_difference=None,
                percentage_deviation=None,
                percentage_deviation_label=None,
                boundary_margin=margin,
                boundary_margin_label=f"{margin}{unit_suffix} above {op_label} {low_s}",
                formula=f"{raw_val_str} - {low_s} = {margin}{unit_suffix} margin ({raw_val_str} {op_label} {low_s})",
                unit=unit,
                step_by_step=steps,
            ),
            RangeIndicator(
                kind="lower_bound",
                lower_limit=float(low),
                upper_limit=None,
                observed_numeric=float(val),
                marker_position_pct=65.0,
                zone="within",
                distance_label=f"Satisfies minimum ({margin}{unit_suffix} above {low_s})",
            ),
            steps,
        )

    # Unreachable fallback for type checking
    raise ValueError(f"Unsupported numeric interval kind: {interval.kind}")


def _compute_numeric_range_comparison(
    *,
    observed_low: Decimal,
    observed_high: Decimal,
    raw_value: str,
    interval: ParsedReferenceInterval,
    unit: str | None,
) -> tuple[
    ExplanationStatus,
    str,
    CalculationBreakdown,
    RangeIndicator,
    list[str],
    str,
]:
    low = interval.lower
    high = interval.upper
    if low is None or high is None:
        raise ValueError("Numeric range comparison requires two reference bounds.")

    low_s = interval.raw_lower or _fmt_num(low)
    high_s = interval.raw_upper or _fmt_num(high)
    observed_low_s = _fmt_num(observed_low)
    observed_high_s = _fmt_num(observed_high)
    unit_suffix = f" {unit}" if unit else ""
    steps = [
        f"Extracted result is the interval {raw_value}{unit_suffix}, not a single numeric value.",
        f"Printed laboratory interval is {low_s}–{high_s}{unit_suffix}.",
    ]

    if observed_low >= low and observed_high <= high:
        rule = "Observed numeric interval is wholly within the inclusive printed interval"
        why = (
            f"The reported interval ({raw_value}{unit_suffix}) lies wholly within "
            f"the printed laboratory interval ({low_s}–{high_s}{unit_suffix})."
        )
        steps.append(
            "Both observed endpoints are within the printed limits; no single-point deviation or gauge marker is calculated."
        )
        calc = CalculationBreakdown(
            compared_boundary="both_limits",
            limit_value=f"{low_s}–{high_s}",
            observed_value=raw_value,
            formula=f"{observed_low_s} ≥ {low_s} and {observed_high_s} ≤ {high_s}",
            unit=unit,
            step_by_step=steps,
        )
        indicator = RangeIndicator(
            kind="observed_interval",
            lower_limit=float(low),
            upper_limit=float(high),
            zone="within",
            distance_label="Reported result is an interval; a single-point gauge is not shown.",
        )
        return "within_range", rule, calc, indicator, steps, why

    if observed_high < low:
        gap = low - observed_high
        gap_s = _fmt_num(gap)
        percentage = float(round(gap / abs(low) * Decimal(100), 2)) if low != 0 else None
        pct_label = f"{percentage:.2f}%" if percentage is not None else None
        formula = (
            f"({low_s} - {observed_high_s}) ÷ {_fmt_num(abs(low))} × 100 = {pct_label}"
            if pct_label
            else f"{low_s} - {observed_high_s} = {gap_s}"
        )
        steps.append(
            f"The full reported interval is below the lower limit; its nearest endpoint ({observed_high_s}{unit_suffix}) is {gap_s}{unit_suffix} below {low_s}{unit_suffix}."
        )
        if pct_label:
            steps.append(f"Deviation of the nearest endpoint from the lower limit: {formula}.")
        calc = CalculationBreakdown(
            compared_boundary="lower_limit",
            limit_value=low_s,
            observed_value=raw_value,
            difference=f"-{gap_s}",
            absolute_difference=gap_s,
            percentage_deviation=percentage,
            percentage_deviation_label=pct_label,
            formula=formula,
            unit=unit,
            step_by_step=steps,
        )
        span = high - low
        marker = (
            max(-18.0, min(0.0, round(float((observed_high - low) / span * 100), 1)))
            if span > 0
            else 8.0
        )
        indicator = RangeIndicator(
            kind="two_sided",
            lower_limit=float(low),
            upper_limit=float(high),
            observed_numeric=float(observed_high),
            marker_position_pct=marker,
            zone="below",
            distance_label=f"Nearest reported endpoint is {gap_s}{unit_suffix} below the lower limit",
        )
        why = (
            f"The full reported interval ({raw_value}{unit_suffix}) is below the printed "
            f"lower limit ({low_s}{unit_suffix}); the nearest endpoint is {gap_s}{unit_suffix} below."
        )
        return "below_range", "Observed interval is below the printed lower limit", calc, indicator, steps, why

    if observed_low > high:
        gap = observed_low - high
        gap_s = _fmt_num(gap)
        percentage = float(round(gap / abs(high) * Decimal(100), 2)) if high != 0 else None
        pct_label = f"{percentage:.2f}%" if percentage is not None else None
        formula = (
            f"({observed_low_s} - {high_s}) ÷ {_fmt_num(abs(high))} × 100 = {pct_label}"
            if pct_label
            else f"{observed_low_s} - {high_s} = {gap_s}"
        )
        steps.append(
            f"The full reported interval is above the upper limit; its nearest endpoint ({observed_low_s}{unit_suffix}) is {gap_s}{unit_suffix} above {high_s}{unit_suffix}."
        )
        if pct_label:
            steps.append(f"Deviation of the nearest endpoint from the upper limit: {formula}.")
        calc = CalculationBreakdown(
            compared_boundary="upper_limit",
            limit_value=high_s,
            observed_value=raw_value,
            difference=f"+{gap_s}",
            absolute_difference=gap_s,
            percentage_deviation=percentage,
            percentage_deviation_label=pct_label,
            formula=formula,
            unit=unit,
            step_by_step=steps,
        )
        span = high - low
        marker = (
            max(100.0, min(118.0, round(float((observed_low - low) / span * 100), 1)))
            if span > 0
            else 112.0
        )
        indicator = RangeIndicator(
            kind="two_sided",
            lower_limit=float(low),
            upper_limit=float(high),
            observed_numeric=float(observed_low),
            marker_position_pct=marker,
            zone="above",
            distance_label=f"Nearest reported endpoint is {gap_s}{unit_suffix} above the upper limit",
        )
        why = (
            f"The full reported interval ({raw_value}{unit_suffix}) is above the printed "
            f"upper limit ({high_s}{unit_suffix}); the nearest endpoint is {gap_s}{unit_suffix} above."
        )
        return "above_range", "Observed interval is above the printed upper limit", calc, indicator, steps, why

    rule = "Observed numeric interval overlaps a printed boundary"
    why = (
        f"The reported interval ({raw_value}{unit_suffix}) overlaps a boundary of the "
        f"printed laboratory interval ({low_s}–{high_s}{unit_suffix}); a single classification cannot be established."
    )
    steps.append(
        "The reported interval is not wholly inside or wholly outside the printed interval; no deviation percentage is calculated."
    )
    calc = CalculationBreakdown(
        compared_boundary="both_limits",
        limit_value=f"{low_s}–{high_s}",
        observed_value=raw_value,
        formula="Observed interval overlaps a reference boundary",
        unit=unit,
        step_by_step=steps,
    )
    indicator = RangeIndicator(
        kind="unavailable",
        lower_limit=float(low),
        upper_limit=float(high),
        zone="unavailable",
        distance_label="Reported interval overlaps a boundary; no single-point gauge is shown.",
    )
    return "uncertain", rule, calc, indicator, steps, why


def evaluate_parameter_xai(
    record: ParameterRecord,
    all_records: list[ParameterRecord],
) -> DeterministicParameterXAI:
    """Build complete Layer-1 deterministic XAI evidence, calculations, and traceability for one parameter."""
    unit = record.unit
    unit_suffix = f" {unit}" if unit else ""
    flag_kind = _normalize_flag(record.result_flag)
    interval = parse_reference_interval(record.reference_range)
    observed_range = _parse_observed_numeric_range(record.value)
    val_dec, val_raw = _to_decimal(record.value)
    reference_unit = _extract_reference_unit(record.reference_range)
    unit_mismatch_reason: str | None = None
    if reference_unit:
        if unit is None:
            unit_mismatch_reason = (
                f"The printed reference interval uses {reference_unit}, but the result unit is missing; "
                "numeric comparison and unit conversion were not performed."
            )
        elif canonicalize_unit_for_compare(reference_unit) != canonicalize_unit_for_compare(unit):
            unit_mismatch_reason = (
                f"The printed reference interval uses {reference_unit} while the extracted result uses {unit}; "
                "numeric comparison and unit conversion were not performed."
            )
        if unit_mismatch_reason:
            interval = ParsedReferenceInterval(kind="unparsed")

    limitations: list[str] = []
    if record.unit is None:
        limitations.append("No measurement unit was printed beside this parameter in the report.")
    if record.reference_range is None:
        limitations.append("No laboratory reference interval was printed for numerical comparison.")
    if unit_mismatch_reason:
        limitations.append(unit_mismatch_reason)
    elif interval.kind == "unparsed" and record.reference_range:
        limitations.append(
            "The printed reference text contains a labeled, stratified, or otherwise unsupported format; no single interval was selected for comparison."
        )
    if record.confidence != "high":
        limitations.append(
            f"Extraction confidence is marked '{record.confidence}'; verify directly against the source document."
        )
    if record.remarks:
        limitations.append(f"Laboratory comment recorded: {record.remarks}.")
    for warn in record.validation_warnings:
        if warn not in limitations:
            limitations.append(warn)

    source_loc = record.source_location.location_label if record.source_location else None
    source_flag_display = record.result_flag if record.result_flag else "None printed"
    flag_conflict = False

    # Collect related parameters present in THIS report
    my_group = _group_for_parameter(record.parameter)
    related_params: list[RelatedParameterSummary] = []
    if my_group:
        for other in all_records:
            if other.parameter.strip().lower() == record.parameter.strip().lower():
                continue
            if _group_for_parameter(other.parameter) == my_group:
                related_params.append(
                    RelatedParameterSummary(
                        parameter=other.parameter,
                        value=other.value,
                        unit=other.unit,
                        reference_range=other.reference_range,
                        result_flag=other.result_flag,
                        extraction_status=other.extraction_status,
                        group=my_group,
                    )
                )
            if len(related_params) >= 6:
                break

    # Branch 1: Missing value (never treat as zero)
    if record.value is None:
        why = (
            f"'{record.parameter}' is blank or unpopulated in the extracted report"
            + (f" (source: {source_loc})" if source_loc else "")
            + "; it is preserved as missing rather than treated as zero."
        )
        steps = [
            f"Extracted observed value is null (missing/blank in source document).",
            "Rule applied: Missing values are never inferred or converted to zero.",
            "Classification outcome: missing_value.",
        ]
        calc = CalculationBreakdown(
            compared_boundary="unavailable",
            observed_value=None,
            unit=unit,
            step_by_step=steps,
        )
        rng_ind = RangeIndicator(
            kind=interval.kind if interval.kind in {"two_sided", "upper_bound", "lower_bound"} else "unavailable",
            lower_limit=float(interval.lower) if interval.lower is not None else None,
            upper_limit=float(interval.upper) if interval.upper is not None else None,
            zone="unavailable",
            distance_label="Observed value missing in report",
        )
        status: ExplanationStatus = "missing_value"
        calc_comp_text = "Not calculable (observed value is missing)"
        applied_rule = "Missing observed value preservation rule"

    # Numeric ranges are compared as intervals; a single-point percentage/gauge is not invented.
    elif (
        observed_range is not None
        and interval.kind == "two_sided"
        and interval.lower is not None
        and interval.upper is not None
    ):
        (
            calc_status,
            applied_rule,
            calc,
            rng_ind,
            steps,
            calc_why,
        ) = _compute_numeric_range_comparison(
            observed_low=observed_range[0],
            observed_high=observed_range[1],
            raw_value=record.value or "",
            interval=interval,
            unit=unit,
        )
        calc_comp_text = rng_ind.distance_label
        flag_conflict = (
            flag_kind == "low"
            and calc_status in {"within_range", "above_range"}
        ) or (
            flag_kind == "high"
            and calc_status in {"within_range", "below_range"}
        )

        if record.extraction_status == "ambiguous":
            status = "uncertain"
            why = (
                f"Conflicting extracted records exist for {record.parameter}; "
                "the interval comparison cannot resolve the source conflict."
            )
        elif flag_conflict:
            status = "uncertain"
            limitations.insert(
                0,
                f"Flag conflict detected: source report printed flag '{record.result_flag}', whereas interval comparison against '{record.reference_range}' gives '{calc_status.replace('_', ' ')}'. Source flag is preserved.",
            )
            steps.append(
                f"Source flag check: printed flag '{record.result_flag}' conflicts with the interval comparison ('{calc_status}'); classification is uncertain."
            )
            why = (
                f"The source flag '{record.result_flag}' conflicts with the comparison of reported interval "
                f"{record.value}{unit_suffix} against {record.reference_range}; neither is silently overridden."
            )
        else:
            status = calc_status
            why = calc_why

    # Branch 2: Numeric value + Numeric interval -> exact deterministic arithmetic
    elif (
        val_dec is not None
        and val_raw is not None
        and interval.kind in {"two_sided", "upper_bound", "lower_bound"}
    ):
        (
            calc_status,
            applied_rule,
            calc,
            rng_ind,
            steps,
        ) = _compute_numeric_comparison(
            val=val_dec,
            raw_val_str=val_raw,
            interval=interval,
            unit=unit,
        )
        calc_comp_text = rng_ind.distance_label

        # Detect potential conflict between printed flag and calculated range status
        if flag_kind == "low" and calc_status != "below_range":
            flag_conflict = True
        elif flag_kind == "high" and calc_status != "above_range":
            flag_conflict = True

        # Ambiguous duplicates still honor flag/calc nuance while keeping uncertainty note
        if record.extraction_status == "ambiguous":
            limitations.insert(
                0,
                "Multiple conflicting entries for this parameter appeared in the report; verify against original values.",
            )

        if flag_conflict:
            limitations.insert(
                0,
                f"Flag conflict detected: source report printed flag '{record.result_flag}', whereas numeric comparison against '{record.reference_range}' gives '{calc_status.replace('_', ' ')}'. Source flag is preserved.",
            )
            steps.append(
                f"Source flag check: printed flag '{record.result_flag}' conflicts with numeric comparison ('{calc_status}'); conflict surfaced explicitly."
            )
        if record.extraction_status == "ambiguous":
            status = "uncertain"
            why = (
                f"Conflicting duplicate measurements were detected for {record.parameter}; deterministic comparison against {record.reference_range} cannot resolve the source conflict automatically."
            )
        elif flag_conflict:
            status = "uncertain"
            why = (
                f"Source report printed flag '{record.result_flag}' for {record.parameter} ({record.value}{unit_suffix}), "
                f"which conflicts with the printed interval comparison ({record.reference_range}: {rng_ind.distance_label})."
            )
        else:
            status = calc_status
            if calc_status == "below_range":
                pct_note = f" ({calc.percentage_deviation_label})" if calc.percentage_deviation_label else ""
                why = (
                    f"Observed value ({record.value}{unit_suffix}) is {calc.absolute_difference}{unit_suffix}{pct_note} below the printed lower limit ({calc.limit_value}{unit_suffix})."
                    + (f" Source report also printed flag '{record.result_flag}'." if record.result_flag else " Derived by comparing value against printed reference interval (no source flag printed).")
                )
            elif calc_status == "above_range":
                pct_note = f" ({calc.percentage_deviation_label})" if calc.percentage_deviation_label else ""
                why = (
                    f"Observed value ({record.value}{unit_suffix}) is {calc.absolute_difference}{unit_suffix}{pct_note} above the printed upper limit ({calc.limit_value}{unit_suffix})."
                    + (f" Source report also printed flag '{record.result_flag}'." if record.result_flag else " Derived by comparing value against printed reference interval (no source flag printed).")
                )
            else:
                why = (
                    f"Observed value ({record.value}{unit_suffix}) lies within the printed reference interval ({record.reference_range})."
                )
    else:
        # Branch 3: Qualitative value, missing reference range, or non-numeric comparison
        if flag_kind == "low":
            status = "below_range"
            applied_rule = "Source-reported flag classification (reference bounds unavailable for arithmetic)"
            why = f"Source report marked {record.parameter} ({record.value}{unit_suffix}) with flag '{record.result_flag}'. No calculable reference bounds were available for percentage deviation."
        elif flag_kind == "high":
            status = "above_range"
            applied_rule = "Source-reported flag classification (reference bounds unavailable for arithmetic)"
            why = f"Source report marked {record.parameter} ({record.value}{unit_suffix}) with flag '{record.result_flag}'. No calculable reference bounds were available for percentage deviation."
        elif flag_kind == "other":
            status = "flagged"
            applied_rule = "Source-reported remark/flag preservation"
            why = f"Source report attached flag '{record.result_flag}' to {record.parameter} ({record.value}{unit_suffix})."
        elif record.reference_range is None:
            status = "range_unavailable"
            applied_rule = "Absent reference interval rule (cannot claim normal)"
            why = f"Observed value is {record.value}{unit_suffix}, and no laboratory reference interval was printed; normality cannot be determined without a printed interval."
        elif unit_mismatch_reason:
            status = "range_unavailable"
            applied_rule = "Unit mismatch rule (no unsupported unit conversion)"
            why = unit_mismatch_reason
        elif is_qualitative_result(record.value):
            status = "qualitative_reported"
            applied_rule = "Qualitative finding preservation rule"
            why = (
                f"Qualitative observation '{record.value}{unit_suffix}' is reported"
                + (f" alongside reference context '{record.reference_range}'." if record.reference_range else ".")
            )
            if "Qualitative value cannot be numerically subtracted" not in limitations:
                limitations.append("Qualitative observation: numeric difference and percentage deviation do not apply.")
        elif interval.kind == "qualitative":
            status = "range_unavailable"
            applied_rule = "Qualitative reference description rule"
            why = (
                f"The result ({record.value}{unit_suffix}) is numeric, but the printed reference text "
                f"('{record.reference_range}') is descriptive rather than a numeric interval."
            )
        elif val_dec is None:
            status = "uncertain"
            applied_rule = "Non-scalar numeric result rule"
            why = (
                f"The reported result ('{record.value}') is not a single numeric value that can be "
                "compared safely with the available reference information."
            )
            limitations.append(
                "The result is a numeric range or comparator, but a safe comparison could not be established."
            )
        else:
            status = "range_unavailable"
            applied_rule = "Non-numeric reference interval rule"
            why = f"Observed value is {record.value}{unit_suffix} alongside printed reference text '{record.reference_range}', which does not specify calculable numeric bounds."

        steps = [
            f"Extracted value: {record.value}{unit_suffix}; printed reference interval: {record.reference_range or 'Not listed'}.",
            f"Applied rule: {applied_rule}.",
            "Percentage deviation is not calculated when a single numeric result and compatible numeric boundaries are unavailable.",
            f"Classification outcome: {status}.",
        ]
        calc = CalculationBreakdown(
            compared_boundary="unavailable",
            observed_value=record.value,
            unit=unit,
            step_by_step=steps,
        )
        rng_ind = RangeIndicator(
            kind="unavailable",
            zone="unavailable",
            distance_label=(
                "No numeric interval available for boundary distance"
                if record.reference_range
                else "Reference interval not listed in report"
            ),
        )
        calc_comp_text = (
            f"Marked '{record.result_flag}' in report (no numeric bounds)"
            if record.result_flag
            else ("Qualitative comparison" if status == "qualitative_reported" else "Cannot compare numerically (reference interval unavailable)")
        )

    evidence: list[EvidenceItem] = [
        EvidenceItem(
            label="Extracted value",
            value=f"{record.value}{unit_suffix}" if record.value is not None else "Blank / Missing (null)",
            source="Report extraction",
        ),
        EvidenceItem(
            label="Printed unit",
            value=record.unit if record.unit else "Missing in report",
            source="Report extraction",
        ),
        EvidenceItem(
            label="Printed interval",
            value=record.reference_range if record.reference_range else "Not listed in report",
            source="Report extraction",
        ),
        EvidenceItem(
            label="Source flag",
            value=source_flag_display,
            source="Report extraction",
        ),
        EvidenceItem(
            label="Calculated comparison",
            value=calc_comp_text,
            source="Deterministic comparator",
        ),
        EvidenceItem(
            label="Source provenance",
            value=f"{source_loc or 'Document text'} · Status: {record.extraction_status} ({record.confidence} confidence)",
            source="Document provenance",
        ),
    ]

    flag_conflict_bool = flag_conflict
    if record.value is None:
        does_not_tell = (
            f"A blank field for '{record.parameter}' means no value was present in the uploaded report; it does not imply a normal or zero result."
        )
    elif status in {"below_range", "above_range", "flagged"}:
        does_not_tell = (
            f"An isolated out-of-range reading for '{record.parameter}' does not independently diagnose its underlying cause or indicate treatment; clinical history and related panel markers must be reviewed by a clinician."
        )
    elif status == "range_unavailable":
        if unit_mismatch_reason:
            does_not_tell = unit_mismatch_reason
        elif record.reference_range is None:
            does_not_tell = (
                f"Because no reference interval was printed beside '{record.parameter}', Hermeneus cannot establish whether this measurement is within, below, or above expected limits."
            )
        else:
            does_not_tell = (
                f"The printed reference text for '{record.parameter}' cannot be safely reduced to one compatible numeric interval; no range classification is assigned."
            )
    elif status == "uncertain":
        if flag_conflict_bool:
            does_not_tell = (
                f"The printed flag and deterministic comparison disagree for '{record.parameter}'; this result alone cannot resolve which source interpretation should be used."
            )
        else:
            does_not_tell = (
                f"The extracted value or printed interval for '{record.parameter}' spans or lacks enough compatible information to assign one range classification."
            )
    else:
        does_not_tell = (
            f"A single laboratory parameter within printed limits does not independently rule out clinical conditions; results are always interpreted in full clinical context."
        )

    return DeterministicParameterXAI(
        parameter=record.parameter,
        classification=status,
        completeness_status=record.extraction_status,
        confidence=record.confidence,
        source_location=source_loc,
        source_flag=record.result_flag,
        flag_source_type=(
            "conflict"
            if flag_conflict_bool
            else ("source_flag" if flag_kind is not None else ("calculated" if status in {"below_range", "above_range"} else None))
        ),
        flag_conflict=flag_conflict_bool,
        why_classified_summary=why,
        calculation=calc,
        range_indicator=rng_ind,
        evidence=evidence,
        related_parameters=related_params,
        limitations=limitations,
        what_this_does_not_tell_us=does_not_tell,
        reasoning_trace=ReasoningTrace(
            input_evidence=[
                f"Observed={record.value if record.value is not None else 'null'}",
                f"Unit={record.unit or 'missing'}",
                f"Reference={record.reference_range or 'missing'}",
                f"SourceFlag={record.result_flag or 'none'}",
                f"ExtractionStatus={record.extraction_status}",
            ],
            applied_rule=applied_rule,
            mathematical_calculation=calc.formula or "No numeric boundary arithmetic applicable",
            classification_outcome=status,
            supporting_evidence=[f"{ev.label}: {ev.value}" for ev in evidence[:5]],
            limitations=limitations,
        ),
    )


def build_deterministic_report_xai(
    report: ReportExtractionResponse,
) -> tuple[DeterministicReportOverviewXAI, list[DeterministicParameterXAI]]:
    """Compute complete deterministic Layer-1 XAI across all extracted parameters plus report overview."""
    param_xais = [
        evaluate_parameter_xai(rec, report.parameters) for rec in report.parameters
    ]

    below_count = sum(1 for x in param_xais if x.classification == "below_range")
    above_count = sum(1 for x in param_xais if x.classification == "above_range")
    within_count = sum(1 for x in param_xais if x.classification == "within_range")
    qual_count = sum(1 for x in param_xais if x.classification == "qualitative_reported")
    missing_val_count = sum(1 for x in param_xais if x.classification == "missing_value")
    no_range_count = sum(1 for x in param_xais if x.classification == "range_unavailable")
    flagged_other_count = sum(1 for x in param_xais if x.classification == "flagged")
    uncertain_count = sum(1 for x in param_xais if x.classification == "uncertain")
    conflict_count = sum(1 for x in param_xais if x.flag_conflict)

    source_flagged: list[OverviewFindingReason] = []
    calc_only_flagged: list[OverviewFindingReason] = []
    for rec, xai in zip(report.parameters, param_xais):
        unit_s = f" {rec.unit}" if rec.unit else ""
        if _normalize_flag(rec.result_flag) is not None or xai.classification == "flagged":
            source_flagged.append(
                OverviewFindingReason(
                    parameter=rec.parameter,
                    observed=f"{rec.value}{unit_s}" if rec.value is not None else "Missing",
                    reference_range=rec.reference_range,
                    source_flag=rec.result_flag,
                    classification=xai.classification,
                    why_highlighted=xai.why_classified_summary,
                )
            )
        elif xai.classification in {"below_range", "above_range"}:
            calc_only_flagged.append(
                OverviewFindingReason(
                    parameter=rec.parameter,
                    observed=f"{rec.value}{unit_s}" if rec.value is not None else "Missing",
                    reference_range=rec.reference_range,
                    source_flag=None,
                    classification=xai.classification,
                    why_highlighted=xai.why_classified_summary,
                )
            )

    missing_unit_params = [r.parameter for r in report.parameters if not r.unit]
    missing_range_params = [r.parameter for r in report.parameters if r.reference_range is None]

    groups_map: dict[str, list[str]] = {}
    for rec in report.parameters:
        grp = _group_for_parameter(rec.parameter)
        if grp:
            groups_map.setdefault(grp, []).append(rec.parameter)
    param_groups = [
        ParameterGroupSummary(group_name=g, count=len(names), parameters=names)
        for g, names in groups_map.items()
    ]

    ab_entries = sum(p.total_count for p in report.antibiotic_sensitivity_panels)
    what_contains = (
        f"This {report.report_type.replace('_', ' ')} contains {len(report.parameters)} structured laboratory parameter(s) "
        f"({report.complete_count} complete, {report.partial_count} partial"
        + (f", {report.ambiguous_count} ambiguous" if report.ambiguous_count else "")
        + (f", {report.failed_count} failed" if report.failed_count else "")
        + ")"
        + (f" and {ab_entries} antibiotic susceptibility panel entry/entries kept separately." if ab_entries else ".")
    )

    cannot_establish = [
        "Cannot diagnose conditions, predict outcomes, or recommend medication/dosages from extracted numbers alone.",
    ]
    if missing_range_params:
        cannot_establish.append(
            f"{len(missing_range_params)} parameter(s) lack a printed laboratory reference interval, so normal vs abnormal range status cannot be derived for them."
        )
    if missing_unit_params:
        cannot_establish.append(
            f"{len(missing_unit_params)} parameter(s) lack a printed unit; units are preserved as blank without guessing."
        )
    if missing_val_count:
        cannot_establish.append(
            f"{missing_val_count} parameter(s) have blank/missing observed values in the report and are never treated as zero."
        )
    if conflict_count:
        cannot_establish.append(
            f"{conflict_count} parameter(s) show a conflict between the printed laboratory flag and numeric comparison against the printed reference range."
        )
    if uncertain_count:
        cannot_establish.append(
            f"{uncertain_count} parameter(s) could not be assigned one range classification from the available value and interval evidence."
        )

    how_generated = [
        f"Total parameter breakdown ({len(report.parameters)}) equals extracted numeric/qualitative rows in report tables and narratives ({report.complete_count} complete + {report.partial_count} partial + {report.ambiguous_count} ambiguous + {report.failed_count} failed).",
        f"Classification counts come deterministically from printed reference intervals and flags: {within_count} within range, {below_count} below range, {above_count} above range, {uncertain_count} uncertain, {qual_count} qualitative, {no_range_count} missing interval, {missing_val_count} blank value"
        + (f", {flagged_other_count} flagged." if flagged_other_count else "."),
        f"Source-reported flags ({len(source_flagged)}) are tracked separately from calculated interval comparisons without source flags ({len(calc_only_flagged)}).",
        "Related-parameter groups match co-occurring extracted items by panel family; no statistical correlation or diagnosis is implied.",
        "Any extracted microbiology susceptibility entries remain completely separated from numeric parameter counts.",
    ]

    overview = DeterministicReportOverviewXAI(
        total_parameters=len(report.parameters),
        complete_count=report.complete_count,
        partial_count=report.partial_count,
        ambiguous_count=report.ambiguous_count,
        failed_count=report.failed_count,
        below_range_count=below_count,
        within_range_count=within_count,
        above_range_count=above_count,
        qualitative_count=qual_count,
        missing_value_count=missing_val_count,
        range_unavailable_count=no_range_count,
        flagged_other_count=flagged_other_count,
        uncertain_count=uncertain_count,
        flag_conflict_count=conflict_count,
        microbiology_entry_count=ab_entries,
        source_flagged_items=source_flagged,
        calculated_out_of_range_items=calc_only_flagged,
        missing_unit_parameters=missing_unit_params,
        missing_range_parameters=missing_range_params,
        parameter_groups=param_groups,
        what_report_contains=what_contains,
        what_report_cannot_establish=cannot_establish,
        how_overview_was_generated=how_generated,
    )
    return overview, param_xais
