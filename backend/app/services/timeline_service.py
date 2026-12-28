"""Health Timeline & Longitudinal Report Comparison service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
import logging
import re
from typing import Any

from fastapi import HTTPException, status

from app.core.config import SARVAM_BASE_URL
from app.db.database import get_db_connection
from app.schemas.explanation import ExplanationLanguage
from app.schemas.report import ParameterRecord, ReportExtractionResponse
from app.schemas.timeline import (
    ComparableParameterComparison,
    DateStatus,
    NonComparableParameterItem,
    NotComparableReason,
    TimelineCompareResponse,
    TimelineComparisonSummary,
    TimelineExplainResponse,
    TimelineObservationPoint,
    TimelineReportMetadataItem,
    TimelineReportsListResponse,
    VerifiedReferenceBand,
)
from app.services.ai_providers import (
    BaseAIProvider,
    GeminiProvider,
    OpenAICompatibleProvider,
    ProviderCallError,
    SarvamProvider,
    TELEMETRY_REGISTRY,
    _provider_post_json,
    build_configured_providers,
)
from app.services.ai_validator import (
    EDUCATIONAL_DISCLAIMER,
    _LOCALIZED_EDUCATIONAL_DISCLAIMERS,
    _check_safety_text,
    _validate_requested_language,
    has_requested_language_script,
)
from app.services.clinical_value_parser import QUALITATIVE_RESULT_TOKENS
from app.services.medical_knowledge import lookup_medical_education
from app.services.metadata_classifier import (
    PARAMETER_CANONICAL_ALIASES,
    normalize_parameter_name,
)
from app.services.text_normalizer import (
    canonicalize_unit_for_compare,
    classify_missing_token,
    normalize_inline_text,
)
from app.services.xai_engine import (
    _fmt_num,
    _group_for_parameter,
    _normalize_flag,
    _to_decimal,
    evaluate_parameter_xai,
    parse_reference_interval,
)

logger = logging.getLogger("hermeneus.timeline")

_DATE_FIELD_PRIORITY: tuple[tuple[str, str], ...] = (
    ("collection_date", "Collection date"),
    ("report_date", "Report date"),
    ("received_date", "Sample received date"),
    ("reviewed_date", "Reviewed date"),
    ("printed_date", "Printed date"),
)

_MONTH_MAP: dict[str, int] = {
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}

# Verified 1:1 equivalent unit notations only — NEVER invent numerical unit conversions.
_VERIFIED_UNIT_EQUIVALENTS: dict[str, str] = {
    "g/dl": "g/dl",
    "gm/dl": "g/dl",
    "g%": "g/dl",
    "gm%": "g/dl",
    "g/l": "g/l",
    "mg/dl": "mg/dl",
    "mg%": "mg/dl",
    "mmol/l": "mmol/l",
    "umol/l": "umol/l",
    "mcmol/l": "umol/l",
    "ug/dl": "ug/dl",
    "mcg/dl": "ug/dl",
    "ug/ml": "ug/ml",
    "mcg/ml": "ug/ml",
    "ng/ml": "ng/ml",
    "pg/ml": "pg/ml",
    "ng/dl": "ng/dl",
    "iu/l": "iu/l",
    "u/l": "u/l",
    "miu/l": "miu/l",
    "uiu/ml": "miu/l",
    "miu/ml": "miu/l",
    "meq/l": "meq/l",
    "%": "%",
    "percent": "%",
    "fl": "fl",
    "pg": "pg",
    "mm/hr": "mm/hr",
    "mm/1sthr": "mm/hr",
    "sec": "sec",
    "s": "sec",
    "seconds": "sec",
    # 1 x10^3/uL == 1 K/uL == 1 thou/uL == 1 x10^9/L
    "10^3/ul": "10^3/ul",
    "x10^3/ul": "10^3/ul",
    "10*3/ul": "10^3/ul",
    "k/ul": "10^3/ul",
    "thou/ul": "10^3/ul",
    "thousand/ul": "10^3/ul",
    "10^9/l": "10^3/ul",
    "x10^9/l": "10^3/ul",
    "10*9/l": "10^3/ul",
    # 1 x10^6/uL == 1 M/uL == 1 mill/uL == 1 x10^12/L
    "10^6/ul": "10^6/ul",
    "x10^6/ul": "10^6/ul",
    "10*6/ul": "10^6/ul",
    "m/ul": "10^6/ul",
    "mill/ul": "10^6/ul",
    "million/ul": "10^6/ul",
    "10^12/l": "10^6/ul",
    "x10^12/l": "10^6/ul",
    "10*12/l": "10^6/ul",
    # 1 /uL == 1 /mm3 == 1 /cumm == 1 cells/uL == 1 cells/cumm
    "/ul": "/ul",
    "cells/ul": "/ul",
    "/mm3": "/ul",
    "cells/mm3": "/ul",
    "/cumm": "/ul",
    "cells/cumm": "/ul",
    "/cu.mm": "/ul",
    "ml/min/1.73m2": "ml/min/1.73m2",
}

_DIMENSIONLESS_KEYWORDS: tuple[str, ...] = (
    "inr",
    "international normalized ratio",
    "specific gravity",
    "ph",
    "ratio",
    "a:g",
    "albumin/globulin",
    "bun/creatinine",
)

_METHODOLOGY_KEYWORDS: tuple[str, ...] = (
    "eclia",
    "clia",
    "elisa",
    "cmia",
    "ria",
    "hplc",
    "jaffe",
    "enzymatic",
    "colorimetric",
    "hexokinase",
    "god-pod",
    "gpo-pap",
    "photometric",
    "turbidimetric",
    "nephelometric",
    "westergren",
    "wintrobe",
    "kinetic",
    "spectrophotometric",
    "electrochemiluminescence",
    "chemiluminescence",
    "ion selective electrode",
    "ise",
    "coulter",
    "flow cytometry",
    "impedance",
)

_SPECIMEN_MAP: dict[str, str] = {
    "urine": "urine",
    "urinary": "urine",
    "csf": "csf",
    "cerebrospinal": "csf",
    "stool": "stool",
    "fecal": "stool",
    "sputum": "sputum",
    "saliva": "saliva",
    "serum": "blood",
    "plasma": "blood",
    "whole blood": "blood",
    "edta": "blood",
    "blood": "blood",
}

_NUMERIC_VALUE_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d+)?|\.\d+)$")
_SAFE_SINGLE_RANGE_LABEL_PREFIX_RE = re.compile(
    r"^\s*(?:desirable|optimal|target|goal|normal|reference(?:\s*(?:range|interval|limits?|values?))?)\s*(?:[:=\-]\s*|\s+)",
    re.I,
)
_MULTI_TIER_OR_STRATIFIED_REF_RE = re.compile(
    r"(?:\||;|\b(?:borderline|high\s*:|low\s*:|very\s+high|male|female|men|women|adult|adults|child|children|pediatric|paediatric|pregnan\w*|trimester|age\s+\d)\b)",
    re.I,
)
_TRAILING_REF_UNIT_RE = re.compile(
    r"([A-Za-zµμ%][A-Za-z0-9µμ*/^.\-]*)\s*$"
)
_COMPARATIVE_UNSAFE_CLAIMS_RE = re.compile(
    r"\b(?:improv(?:e|ed|ing|ement)|worsen(?:ed|ing)?|deteriorat(?:e|ed|ing|ion)|"
    r"recover(?:y|ed|ing)|cured|getting\s+better|getting\s+worse|healthier|"
    r"diagnos(?:e|ed|is)|prescrib(?:e|ed)|start\s+(?:taking|medication)|stop\s+(?:taking|medication))\b",
    re.IGNORECASE,
)


@dataclass
class _LoadedReport:
    summary: TimelineReportMetadataItem
    extraction: ReportExtractionResponse


@dataclass
class _ParsedObservation:
    report: TimelineReportMetadataItem
    record: ParameterRecord
    canonical_key: str
    display_name: str
    specimen_context: str
    methodology: str | None
    canonical_unit: str | None
    display_unit: str | None
    numeric_decimal: Decimal | None
    is_numeric: bool
    is_qualitative: bool
    is_missing_value: bool
    is_ambiguous_extraction: bool
    classification: str
    normalized_flag: str | None
    ref_kind: str
    ref_lower: float | None
    ref_upper: float | None
    ref_lower_inclusive: bool
    ref_upper_inclusive: bool
    is_plottable: bool


_REASON_MESSAGES: dict[str, dict[NotComparableReason, str]] = {
    "en": {
        "incompatible_units": "Units differ across reports without a verified direct conversion ({details}).",
        "missing_unit": "Measurement unit is missing in at least one report, so safe equivalence cannot be verified.",
        "specimen_mismatch": "Specimen sources differ across reports ({details}).",
        "methodology_mismatch": "Laboratory assay methodologies differ across reports ({details}).",
        "qualitative_result": "Qualitative or text-based results cannot be compared as numerical trends.",
        "missing_value": "Fewer than two reports contain a valid recorded value for this parameter.",
        "invalid_numeric_value": "At least one value uses an inequality, range, or non-numeric format that cannot be safely subtracted.",
        "ambiguous_extraction": "At least one observation was flagged as ambiguous during extraction and excluded from numeric trend comparison.",
        "single_observation_only": "Appears in only one selected report, so at least two reports are required for comparison.",
        "duplicate_within_report": "Appears multiple times with conflicting values inside the same report.",
        "missing_report_date": "Fewer than two observations have verified laboratory report dates, so chronological order cannot be established.",
    },
    "hi": {
        "incompatible_units": "रिपोर्टों में इकाइयाँ भिन्न हैं और सत्यापित रूपांतरण उपलब्ध नहीं है ({details})।",
        "missing_unit": "कम से कम एक रिपोर्ट में मापन इकाई अनुपस्थित है, इसलिए सुरक्षित तुलना सत्यापित नहीं की जा सकती।",
        "specimen_mismatch": "रिपोर्टों में नमूने (स्पेसिमेन) के प्रकार भिन्न हैं ({details})।",
        "methodology_mismatch": "रिपोर्टों में प्रयोगशाला जांच पद्धति (मेथडोलॉजी) भिन्न है ({details})।",
        "qualitative_result": "गुणात्मक या टेक्स्ट-आधारित परिणामों की संख्यात्मक तुलना नहीं की जा सकती।",
        "missing_value": "दो से कम रिपोर्टों में इस पैरामीटर का वैध मान दर्ज है।",
        "invalid_numeric_value": "कम से कम एक मान में रेंज या असमानता चिह्न (<, >) है, जिसकी सुरक्षित संख्यात्मक तुलना संभव नहीं है।",
        "ambiguous_extraction": "डेटा निष्कर्षण के दौरान एक मान अस्पष्ट चिह्नित किया गया था, इसलिए इसे ट्रेंड तुलना से बाहर रखा गया है।",
        "single_observation_only": "यह पैरामीटर केवल एक चयनित रिपोर्ट में मौजूद है; तुलना के लिए कम से कम दो रिपोर्ट आवश्यक हैं।",
        "duplicate_within_report": "एक ही रिपोर्ट में इस पैरामीटर की एक से अधिक परस्पर भिन्न प्रविष्टियाँ मिली हैं।",
        "missing_report_date": "दो से कम अवलोकनों में सत्यापित लैब रिपोर्ट तिथि है, इसलिए कालानुक्रमिक क्रम तय नहीं किया जा सकता।",
    },
    "gu": {
        "incompatible_units": "રિપોર્ટ્સમાં એકમો અલગ છે અને ચકાસાયેલ રૂપાંતરણ ઉપલબ્ધ નથી ({details})।",
        "missing_unit": "ઓછામાં ઓછા એક રિપોર્ટમાં માપન એકમ ખૂટે છે, તેથી સુરક્ષિત સરખામણી ચકાસી શકાતી નથી.",
        "specimen_mismatch": "રિપોર્ટ્સમાં નમૂનાના (સ્પેસિમેન) પ્રકાર અલગ છે ({details})।",
        "methodology_mismatch": "રિપોર્ટ્સમાં લેબોરેટરી પરીક્ષણ પદ્ધતિ અલગ છે ({details})।",
        "qualitative_result": "ગુણાત્મક અથવા લખાણ આધારિત પરિણામોની સંખ્યાત્મક સરખામણી થઈ શકતી નથી.",
        "missing_value": "બે કરતાં ઓછા રિપોર્ટ્સમાં આ પેરામીટરનું માન્ય મૂલ્ય નોંધાયેલ છે.",
        "invalid_numeric_value": "ઓછામાં ઓછા એક મૂલ્યમાં શ્રેણી અથવા અસમાનતા ચિહ્ન (<, >) છે, જેની સુરક્ષિત ગણતરી શક્ય નથી.",
        "ambiguous_extraction": "ડેટા એક્સટ્રેક્શન દરમિયાન એક મૂલ્ય અસ્પષ્ટ જણાયું હતું, તેથી તેને ટ્રેન્ડ સરખામણીમાંથી બાકાત રાખવામાં આવ્યું છે.",
        "single_observation_only": "આ પેરામીટર માત્ર એક જ પસંદ કરેલા રિપોર્ટમાં છે; સરખામણી માટે ઓછામાં ઓછા બે રિપોર્ટ જરૂરી છે.",
        "duplicate_within_report": "એક જ રિપોર્ટમાં આ પેરામીટરની એકથી વધુ અલગ નોંધો મળી છે.",
        "missing_report_date": "બે કરતાં ઓછા અવલોકનોમાં ચકાસાયેલ લેબ રિપોર્ટ તારીખ છે, તેથી કાલક્રમ નક્કી કરી શકાતો નથી.",
    },
}


def _strip_time_and_noise(raw: str) -> str:
    cleaned = normalize_inline_text(raw)
    # Remove trailing time portion (e.g., "2026-03-14 08:30 AM" or "14/03/2026, 10:15")
    cleaned = re.sub(
        r"(?:T|\s*,?\s+)\d{1,2}:\d{2}(?::\d{2})?(?:\s*(?:AM|PM|HRS?|IST|UTC|Z))?.*$",
        "",
        cleaned,
        flags=re.IGNORECASE,
    ).strip()
    return cleaned.strip(" ,.;")


def parse_verified_report_date(raw_text: str | None) -> tuple[str | None, str | None, DateStatus, str | None]:
    """Parse laboratory report date strictly without guessing ambiguous DMY vs MDY dates."""
    if not raw_text or not normalize_inline_text(raw_text):
        return None, None, "missing", "No verified laboratory report date was found in report metadata."

    cleaned = _strip_time_and_noise(raw_text)
    if not cleaned:
        return None, None, "missing", "Laboratory report date metadata was blank."

    # 1. Unambiguous ISO YYYY-MM-DD / YYYY/MM/DD / YYYY.MM.DD
    iso_match = re.match(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$", cleaned)
    if iso_match:
        y, m, d = int(iso_match.group(1)), int(iso_match.group(2)), int(iso_match.group(3))
        try:
            dt = date(y, m, d)
            return dt.isoformat(), dt.strftime("%d %b %Y"), "verified", None
        except ValueError:
            return None, None, "missing", f"Invalid calendar date '{cleaned}'."

    # 2. Month-name formats: "12 Jan 2026", "12-January-2026", "Jan 12, 2026"
    dmy_alpha = re.match(r"^(\d{1,2})[\s\-/.,]+([A-Za-z]+)[\s\-/.,]+(\d{4})$", cleaned)
    if dmy_alpha:
        d = int(dmy_alpha.group(1))
        mon = _MONTH_MAP.get(dmy_alpha.group(2).lower())
        y = int(dmy_alpha.group(3))
        if mon:
            try:
                dt = date(y, mon, d)
                return dt.isoformat(), dt.strftime("%d %b %Y"), "verified", None
            except ValueError:
                return None, None, "missing", f"Invalid calendar date '{cleaned}'."

    mdy_alpha = re.match(r"^([A-Za-z]+)[\s\-/.,]+(\d{1,2})[\s\-/.,]+(\d{4})$", cleaned)
    if mdy_alpha:
        mon = _MONTH_MAP.get(mdy_alpha.group(1).lower())
        d = int(mdy_alpha.group(2))
        y = int(mdy_alpha.group(3))
        if mon:
            try:
                dt = date(y, mon, d)
                return dt.isoformat(), dt.strftime("%d %b %Y"), "verified", None
            except ValueError:
                return None, None, "missing", f"Invalid calendar date '{cleaned}'."

    # 3. Numeric AA/BB/YYYY, AA-BB-YYYY, AA.BB.YYYY
    num_match = re.match(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$", cleaned)
    if num_match:
        a, b, y = int(num_match.group(1)), int(num_match.group(2)), int(num_match.group(3))
        if a > 12 and 1 <= b <= 12:
            try:
                dt = date(y, b, a)
                return dt.isoformat(), dt.strftime("%d %b %Y"), "verified", None
            except ValueError:
                return None, None, "missing", f"Invalid calendar date '{cleaned}'."
        if b > 12 and 1 <= a <= 12:
            try:
                dt = date(y, a, b)
                return dt.isoformat(), dt.strftime("%d %b %Y"), "verified", None
            except ValueError:
                return None, None, "missing", f"Invalid calendar date '{cleaned}'."
        if 1 <= a <= 12 and 1 <= b <= 12:
            if a == b:
                dt = date(y, a, b)
                return dt.isoformat(), dt.strftime("%d %b %Y"), "verified", None
            return (
                None,
                None,
                "ambiguous",
                f"Date '{cleaned}' could mean DD/MM/YYYY or MM/DD/YYYY and was not guessed.",
            )
        return None, None, "missing", f"Invalid calendar date '{cleaned}'."

    # 4. 2-digit year numeric dates are treated as ambiguous rather than guessing century/order
    short_year = re.match(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{2})$", cleaned)
    if short_year:
        return (
            None,
            None,
            "ambiguous",
            f"Two-digit year date '{cleaned}' is ambiguous and cannot be safely ordered.",
        )

    return None, None, "missing", f"Could not verify calendar date format for '{cleaned}'."


def _extract_report_date_metadata(
    extraction: ReportExtractionResponse,
) -> tuple[str | None, str | None, str | None, str | None, DateStatus, str | None]:
    fields = extraction.metadata.fields or {}
    for key, label in _DATE_FIELD_PRIORITY:
        raw_val = fields.get(key)
        if raw_val and normalize_inline_text(raw_val):
            iso, display, status_val, note = parse_verified_report_date(raw_val)
            return iso, display, normalize_inline_text(raw_val), label, status_val, note
    return (
        None,
        None,
        None,
        None,
        "missing",
        "No laboratory report or collection date was extracted from document metadata.",
    )


def _normalize_unit(unit: str | None) -> tuple[str | None, str | None]:
    if not unit:
        return None, None
    display = normalize_inline_text(unit)
    if not display:
        return None, None
    comp = canonicalize_unit_for_compare(display)
    comp = comp.replace("µ", "u").replace("μ", "u").replace(" ", "").lower()
    comp = comp.replace("×", "x").replace("✕", "x").replace("*", "^")
    canonical = _VERIFIED_UNIT_EQUIVALENTS.get(comp, comp)
    return canonical, display


def _canonicalize_parameter_identity(record: ParameterRecord) -> tuple[str, str]:
    base_raw = normalize_inline_text(record.normalized_parameter or record.parameter)
    if not base_raw:
        base_raw = normalize_inline_text(record.parameter)
    lowered = re.sub(r"\s+", " ", base_raw.lower()).strip(" :-\u2013")

    if lowered in PARAMETER_CANONICAL_ALIASES:
        canon = PARAMETER_CANONICAL_ALIASES[lowered]
        return canon.lower(), canon

    normalized_via_cls = normalize_parameter_name(base_raw)
    if normalized_via_cls:
        lower_cls = normalized_via_cls.lower().strip()
        if lower_cls in PARAMETER_CANONICAL_ALIASES:
            canon = PARAMETER_CANONICAL_ALIASES[lower_cls]
            return canon.lower(), canon
        return lower_cls, normalized_via_cls

    return lowered, base_raw or record.parameter


def _extract_specimen_context(
    parameter_name: str,
    unit: str | None,
    remarks: str | None,
    report_specimen: str | None,
    section_context: str | None = None,
    explicit_specimen: str | None = None,
) -> str:
    combined_param = f"{parameter_name} {remarks or ''}".lower()
    for token, mapped in _SPECIMEN_MAP.items():
        if re.search(rf"\b{re.escape(token)}\b", combined_param):
            return mapped

    if explicit_specimen and explicit_specimen != "unknown":
        return explicit_specimen

    edu = lookup_medical_education(
        parameter_name,
        unit,
        remarks=remarks,
        section_context=section_context,
        report_specimen=report_specimen,
    )
    if edu and edu.specimen_context and edu.specimen_context != "unknown":
        return edu.specimen_context

    if report_specimen:
        lowered_rep = report_specimen.lower()
        found_specimens: set[str] = set()
        for token, mapped in _SPECIMEN_MAP.items():
            if re.search(rf"\b{re.escape(token)}\b", lowered_rep):
                found_specimens.add(mapped)
        if len(found_specimens) == 1:
            return next(iter(found_specimens))
    return "unknown"


def _extract_methodology(remarks: str | None, report_method: str | None) -> str | None:
    if remarks:
        rem_norm = normalize_inline_text(remarks)
        method_match = re.search(r"\bmethod\s*[:\-]\s*([A-Za-z0-9\s/\-()+]{2,40})", rem_norm, re.I)
        if method_match:
            return normalize_inline_text(method_match.group(1)).lower()
        rem_lower = rem_norm.lower()
        for kw in _METHODOLOGY_KEYWORDS:
            if re.search(rf"\b{re.escape(kw)}\b", rem_lower):
                return kw
    if report_method and normalize_inline_text(report_method):
        return normalize_inline_text(report_method).lower()
    return None


def _is_dimensionless_analyte(canonical_key: str) -> bool:
    return any(kw in canonical_key for kw in _DIMENSIONLESS_KEYWORDS)


def _parse_numeric_observation_value(raw_value: str | None) -> tuple[Decimal | None, bool, bool, bool]:
    """Return (decimal_value, is_numeric, is_qualitative, is_missing_value)."""
    if raw_value is None:
        return None, False, False, True
    cleaned = normalize_inline_text(raw_value)
    if not cleaned or classify_missing_token(cleaned):
        return None, False, False, True

    lowered = cleaned.lower().strip()
    if lowered in QUALITATIVE_RESULT_TOKENS or re.match(r"^[0-4]\+$", lowered):
        return None, False, True, False

    compact = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", cleaned).strip()
    if _NUMERIC_VALUE_RE.match(compact):
        try:
            return Decimal(compact), True, False, False
        except InvalidOperation:
            return None, False, False, False

    # Any letter-containing value (e.g., "Reactive", "Trace", "Normal") is qualitative;
    # symbols like "<0.5", ">100", "10 - 15" are non-subtractable numeric strings.
    if re.search(r"[A-Za-z]", cleaned):
        return None, False, True, False
    return None, False, False, False


def _load_user_reports(user_id: str, report_ids: list[str] | None = None) -> list[_LoadedReport]:
    with get_db_connection() as conn:
        if report_ids is None:
            rows = conn.execute(
                """
                SELECT id, filename, report_type, processing_status, parameter_count,
                       complete_count, partial_count, result_json, created_at
                FROM reports
                WHERE user_id = ?
                ORDER BY created_at DESC
                """,
                (user_id,),
            ).fetchall()
        else:
            unique_ids = list(dict.fromkeys(rid.strip() for rid in report_ids if rid and rid.strip()))
            if not unique_ids:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="At least two distinct report IDs are required for comparison.",
                )
            placeholders = ",".join("?" for _ in unique_ids)
            rows = conn.execute(
                f"""
                SELECT id, filename, report_type, processing_status, parameter_count,
                       complete_count, partial_count, result_json, created_at
                FROM reports
                WHERE user_id = ? AND id IN ({placeholders})
                """,
                (user_id, *unique_ids),
            ).fetchall()
            if len(rows) != len(unique_ids):
                # Do not distinguish missing vs owned by another user to avoid IDOR enumeration.
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="One or more selected reports were not found.",
                )

    loaded: list[_LoadedReport] = []
    for row in rows:
        raw_json = row["result_json"]
        if not raw_json:
            continue
        try:
            extraction = ReportExtractionResponse.model_validate_json(raw_json)
        except Exception as exc:
            logger.warning("Skipping malformed stored result_json for report %s: %s", row["id"], exc)
            continue

        iso, display, raw_dt, dt_source, dt_status, dt_note = _extract_report_date_metadata(extraction)
        specimen = normalize_inline_text((extraction.metadata.fields or {}).get("specimen", "")) or None
        item = TimelineReportMetadataItem(
            report_id=row["id"],
            filename=row["filename"],
            report_type=row["report_type"] or extraction.report_type or "structured_lab_report",
            processing_status=row["processing_status"] or "completed",
            parameter_count=int(row["parameter_count"] or len(extraction.parameters)),
            complete_count=int(row["complete_count"] or 0),
            partial_count=int(row["partial_count"] or 0),
            report_date_iso=iso,
            report_date_display=display,
            report_date_raw=raw_dt,
            report_date_source=dt_source,
            date_status=dt_status,
            date_note=dt_note,
            specimen=specimen,
            uploaded_at=row["created_at"],
        )
        loaded.append(_LoadedReport(summary=item, extraction=extraction))

    return loaded


def _sort_loaded_chronologically(reports: list[_LoadedReport]) -> list[_LoadedReport]:
    # Verified report dates ascending first; unverified/missing sorted deterministically after verified.
    return sorted(
        reports,
        key=lambda item: (
            0 if item.summary.date_status == "verified" else 1,
            item.summary.report_date_iso or "9999-12-31",
            item.summary.uploaded_at,
            item.summary.filename.lower(),
            item.summary.report_id,
        ),
    )


def list_timeline_reports(user_id: str) -> TimelineReportsListResponse:
    """List authenticated user's reports ordered chronologically by verified report dates."""
    loaded = _sort_loaded_chronologically(_load_user_reports(user_id))
    summaries = [r.summary for r in loaded]
    verified_count = sum(1 for r in summaries if r.date_status == "verified")
    return TimelineReportsListResponse(
        reports=summaries,
        total=len(summaries),
        verified_date_count=verified_count,
        missing_or_ambiguous_date_count=len(summaries) - verified_count,
    )


def _format_signed_decimal(delta: Decimal) -> str:
    rounded = delta.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP).normalize()
    text = format(rounded, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if delta > 0:
        return f"+{text}"
    return text


def _build_change_summary(
    *,
    language: ExplanationLanguage,
    parameter_name: str,
    prev_val: str,
    prev_date: str | None,
    latest_val: str,
    latest_date: str | None,
    unit: str | None,
    abs_display: str,
    pct_display: str | None,
    direction: str,
    ref_compatible: bool,
) -> str:
    unit_suffix = f" {unit}" if unit else ""
    prev_date_txt = prev_date or "earlier report"
    latest_date_txt = latest_date or "later report"
    change_detail = f"{abs_display}{unit_suffix}"
    if pct_display:
        change_detail += f", {pct_display}"

    if language == "hi":
        dir_verb = {
            "increased": "बढ़कर",
            "decreased": "घटकर",
            "unchanged": "अपरिवर्तित रहकर",
        }[direction]
        if direction == "unchanged":
            base = (
                f"{parameter_name} {prev_val}{unit_suffix} ({prev_date_txt}) से "
                f"{latest_val}{unit_suffix} ({latest_date_txt}) पर अपरिवर्तित रहा ({change_detail})।"
            )
        else:
            base = (
                f"{parameter_name} {prev_val}{unit_suffix} ({prev_date_txt}) से {dir_verb} "
                f"{latest_val}{unit_suffix} ({latest_date_txt}) हो गया ({change_detail})।"
            )
        if not ref_compatible:
            base += " इन रिपोर्टों की संदर्भ सीमाएँ (रेफरेंस रेंज) अलग थीं।"
        return base

    if language == "gu":
        if direction == "unchanged":
            base = (
                f"{parameter_name} {prev_val}{unit_suffix} ({prev_date_txt}) થી "
                f"{latest_val}{unit_suffix} ({latest_date_txt}) પર યથાવત રહ્યું ({change_detail})।"
            )
        else:
            dir_verb = "વધીને" if direction == "increased" else "ઘટીને"
            base = (
                f"{parameter_name} {prev_val}{unit_suffix} ({prev_date_txt}) થી {dir_verb} "
                f"{latest_val}{unit_suffix} ({latest_date_txt}) થયું ({change_detail})।"
            )
        if not ref_compatible:
            base += " આ રિપોર્ટ્સની રેફરન્સ રેન્જ અલગ હતી."
        return base

    if direction == "unchanged":
        base = (
            f"{parameter_name} remained unchanged at {latest_val}{unit_suffix} "
            f"between {prev_date_txt} and {latest_date_txt} ({change_detail})."
        )
    else:
        base = (
            f"{parameter_name} {direction} from {prev_val}{unit_suffix} ({prev_date_txt}) "
            f"to {latest_val}{unit_suffix} ({latest_date_txt}) ({change_detail})."
        )
    if not ref_compatible:
        base += " Note: reference intervals differed across reports."
    return base


def _localized_reason(
    language: ExplanationLanguage,
    reason_code: NotComparableReason,
    details: str = "",
) -> str:
    template = _REASON_MESSAGES.get(language, _REASON_MESSAGES["en"])[reason_code]
    return template.format(details=details) if "{details}" in template else template


def _to_point(obs: _ParsedObservation) -> TimelineObservationPoint:
    return TimelineObservationPoint(
        report_id=obs.report.report_id,
        filename=obs.report.filename,
        report_date_iso=obs.report.report_date_iso,
        report_date_display=obs.report.report_date_display,
        date_status=obs.report.date_status,
        uploaded_at=obs.report.uploaded_at,
        original_parameter_name=obs.record.parameter,
        raw_value=obs.record.value,
        numeric_value=float(obs.numeric_decimal) if obs.numeric_decimal is not None else None,
        unit=obs.display_unit,
        canonical_unit=obs.canonical_unit,
        reference_range=obs.record.reference_range,
        reference_lower=obs.ref_lower,
        reference_upper=obs.ref_upper,
        reference_kind=obs.ref_kind,
        abnormal_flag=obs.normalized_flag,
        classification=obs.classification,
        extraction_status=obs.record.extraction_status,
        methodology=obs.methodology,
        specimen_context=obs.specimen_context,
        is_numeric=obs.is_numeric,
        is_plottable=obs.is_plottable,
        missing_in_report=False,
    )


def _parse_timeline_reference_interval(
    ref_text: str | None,
    obs_canonical_unit: str | None,
):
    """Safely parse reference intervals, normalizing single benign target prefixes like 'Desirable: <200'."""
    parsed = parse_reference_interval(ref_text)
    if not ref_text or not normalize_inline_text(ref_text):
        return parsed

    cleaned = normalize_inline_text(ref_text)
    # Guard against conflicting embedded units inside reference text itself
    unit_match = _TRAILING_REF_UNIT_RE.search(cleaned)
    if unit_match:
        tok = unit_match.group(1)
        if tok.lower() not in {"to", "less", "than", "below", "above", "least", "up"}:
            canon_ref_unit, _ = _normalize_unit(tok)
            if (
                obs_canonical_unit
                and canon_ref_unit
                and canon_ref_unit in _VERIFIED_UNIT_EQUIVALENTS
                and canon_ref_unit != obs_canonical_unit
            ):
                return parse_reference_interval("unparsed stratified fallback")

    if parsed.kind == "unparsed" and not _MULTI_TIER_OR_STRATIFIED_REF_RE.search(cleaned):
        stripped = _SAFE_SINGLE_RANGE_LABEL_PREFIX_RE.sub("", cleaned).strip()
        if stripped and stripped != cleaned:
            comp_ops = len(re.findall(r"(?:<=|>=|<|>|≤|≥)", stripped))
            if comp_ops <= 1:
                reparsed = parse_reference_interval(stripped)
                if reparsed.kind in {"two_sided", "upper_bound", "lower_bound"}:
                    return reparsed
    return parsed


def _check_verified_reference_band(
    observations: list[_ParsedObservation],
    display_unit: str | None,
) -> tuple[bool, VerifiedReferenceBand | None]:
    parsed_intervals = [
        (
            obs.ref_kind,
            obs.ref_lower,
            obs.ref_upper,
            obs.ref_lower_inclusive,
            obs.ref_upper_inclusive,
            obs.record.reference_range,
        )
        for obs in observations
    ]
    if any(kind in {"unavailable", "unparsed"} for kind, _, _, _, _, _ in parsed_intervals):
        return False, None

    first_kind, first_lower, first_upper, first_li, first_ui, first_text = parsed_intervals[0]
    for kind, lower, upper, li, ui, _ in parsed_intervals[1:]:
        if (
            kind != first_kind
            or lower != first_lower
            or upper != first_upper
            or li != first_li
            or ui != first_ui
        ):
            return False, None

    if first_kind not in {"two_sided", "upper_bound", "lower_bound"} or not first_text:
        return False, None

    return (
        True,
        VerifiedReferenceBand(
            lower=first_lower,
            upper=first_upper,
            kind=first_kind,  # type: ignore[arg-type]
            reference_range_text=first_text,
            unit=display_unit,
        ),
    )


def _build_deterministic_overview(
    *,
    language: ExplanationLanguage,
    reports_count: int,
    comparable_count: int,
    not_comparable_count: int,
    verified_date_count: int,
    unverified_date_count: int,
) -> str:
    if language == "hi":
        text = (
            f"{reports_count} चयनित रिपोर्टों में {comparable_count} तुलना योग्य पैरामीटर और "
            f"{not_comparable_count} अतुलनीय पैरामीटर पाए गए।"
        )
        if unverified_date_count > 0:
            text += f" {unverified_date_count} रिपोर्ट(ओं) में सत्यापित लैब तिथि नहीं है।"
        return text
    if language == "gu":
        text = (
            f"{reports_count} પસંદ કરેલા રિપોર્ટ્સમાં {comparable_count} સરખામણી યોગ્ય પેરામીટર અને "
            f"{not_comparable_count} સરખામણી અયોગ્ય પેરામીટર મળ્યા છે."
        )
        if unverified_date_count > 0:
            text += f" {unverified_date_count} રિપોર્ટ(ઓ)માં ચકાસાયેલ લેબ તારીખ નથી."
        return text
    text = (
        f"Compared {reports_count} selected report(s): {comparable_count} comparable parameter(s) "
        f"and {not_comparable_count} non-comparable item(s) identified from verified extracted records."
    )
    if verified_date_count < reports_count:
        text += (
            f" Note: {unverified_date_count} selected report(s) lack an unambiguous laboratory date "
            "and are excluded from continuous date plotting."
        )
    return text


def compare_user_reports(
    *,
    user_id: str,
    report_ids: list[str],
    language: ExplanationLanguage = "en",
) -> TimelineCompareResponse:
    """Safely match and compare extracted parameters across selected user reports."""
    unique_ids = list(dict.fromkeys(rid.strip() for rid in report_ids if rid and rid.strip()))
    if len(unique_ids) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Select at least two distinct reports to compare.",
        )

    loaded_reports = _sort_loaded_chronologically(_load_user_reports(user_id, unique_ids))
    if len(loaded_reports) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least two processed reports are required for comparison.",
        )

    grouped: dict[str, list[_ParsedObservation]] = {}
    duplicate_keys_by_report: dict[tuple[str, str], int] = {}

    for loaded in loaded_reports:
        rep_meta = loaded.summary
        rep_fields = loaded.extraction.metadata.fields or {}
        rep_specimen = rep_fields.get("specimen")
        rep_method = rep_fields.get("method")
        all_records = loaded.extraction.parameters

        for rec in all_records:
            canon_key, display_name = _canonicalize_parameter_identity(rec)
            if not canon_key:
                continue
            specimen_ctx = _extract_specimen_context(
                rec.parameter,
                rec.unit,
                rec.remarks,
                rep_specimen,
                section_context=getattr(rec, "section_context", None),
                explicit_specimen=getattr(rec, "specimen_context", None),
            )
            methodology = _extract_methodology(rec.remarks, rep_method)
            canon_unit, display_unit = _normalize_unit(rec.unit)
            num_dec, is_num, is_qual, is_missing = _parse_numeric_observation_value(rec.value)
            is_ambiguous = rec.extraction_status == "ambiguous"

            xai = evaluate_parameter_xai(rec, all_records)
            parsed_ref = _parse_timeline_reference_interval(rec.reference_range, canon_unit)
            ref_lower = float(parsed_ref.lower) if parsed_ref.lower is not None else None
            ref_upper = float(parsed_ref.upper) if parsed_ref.upper is not None else None

            is_plottable = (
                is_num
                and not is_ambiguous
                and rep_meta.date_status == "verified"
                and rep_meta.report_date_iso is not None
            )

            obs = _ParsedObservation(
                report=rep_meta,
                record=rec,
                canonical_key=canon_key,
                display_name=display_name,
                specimen_context=specimen_ctx,
                methodology=methodology,
                canonical_unit=canon_unit,
                display_unit=display_unit,
                numeric_decimal=num_dec,
                is_numeric=is_num,
                is_qualitative=is_qual,
                is_missing_value=is_missing,
                is_ambiguous_extraction=is_ambiguous,
                classification=xai.classification,
                normalized_flag=_normalize_flag(rec.result_flag),
                ref_kind=parsed_ref.kind,
                ref_lower=ref_lower,
                ref_upper=ref_upper,
                ref_lower_inclusive=parsed_ref.lower_inclusive,
                ref_upper_inclusive=parsed_ref.upper_inclusive,
                is_plottable=is_plottable,
            )

            grouped.setdefault(canon_key, []).append(obs)
            dup_pair = (rep_meta.report_id, canon_key)
            duplicate_keys_by_report[dup_pair] = duplicate_keys_by_report.get(dup_pair, 0) + 1

    comparable_items: list[ComparableParameterComparison] = []
    non_comparable_items: list[NonComparableParameterItem] = []

    for canon_key, obs_list in grouped.items():
        rep_names = [obs.display_name for obs in obs_list if obs.display_name]
        param_display = rep_names[0] if rep_names else canon_key
        comparison_id = re.sub(r"[^a-z0-9]+", "_", canon_key).strip("_") or "param"

        distinct_reports = {obs.report.report_id for obs in obs_list}
        units_observed = sorted({obs.display_unit for obs in obs_list if obs.display_unit})
        specimens_observed = sorted({obs.specimen_context for obs in obs_list if obs.specimen_context != "unknown"})
        methods_observed = sorted({obs.methodology for obs in obs_list if obs.methodology})
        raw_points = [_to_point(obs) for obs in obs_list]

        def _add_non_comparable(reason_code: NotComparableReason, details: str = "") -> None:
            non_comparable_items.append(
                NonComparableParameterItem(
                    comparison_id=comparison_id,
                    canonical_key=canon_key,
                    parameter_name=param_display,
                    reason_code=reason_code,
                    reason_summary=_localized_reason(language, reason_code, details),
                    units_observed=units_observed,
                    specimens_observed=specimens_observed,
                    methodologies_observed=methods_observed,
                    observations=raw_points,
                )
            )

        # 1. Must appear in >= 2 reports
        if len(distinct_reports) < 2:
            _add_non_comparable("single_observation_only")
            continue

        # 2. Duplicate entries inside the same report for this canonical identity
        if any(
            duplicate_keys_by_report.get((obs.report.report_id, canon_key), 0) > 1
            for obs in obs_list
        ):
            _add_non_comparable("duplicate_within_report")
            continue

        # 3. Specimen compatibility (reject when distinct known specimen compartments conflict)
        known_specimens = {obs.specimen_context for obs in obs_list if obs.specimen_context != "unknown"}
        if len(known_specimens) > 1:
            _add_non_comparable("specimen_mismatch", ", ".join(sorted(known_specimens)))
            continue

        # 4. Methodology compatibility (reject when explicit assay methodologies conflict)
        if len(methods_observed) > 1:
            _add_non_comparable("methodology_mismatch", ", ".join(methods_observed))
            continue

        # 5. Ambiguous extraction or qualitative results cannot be trend-compared numerically
        if any(obs.is_qualitative for obs in obs_list):
            _add_non_comparable("qualitative_result")
            continue
        if any(obs.is_ambiguous_extraction for obs in obs_list):
            _add_non_comparable("ambiguous_extraction")
            continue

        # 6. Strict unit checks on non-missing observations
        non_missing_obs = [obs for obs in obs_list if not obs.is_missing_value]
        if len(non_missing_obs) < 2:
            _add_non_comparable("missing_value")
            continue

        if any(not obs.is_numeric for obs in non_missing_obs):
            _add_non_comparable("invalid_numeric_value")
            continue

        canon_units = {obs.canonical_unit for obs in non_missing_obs if obs.canonical_unit is not None}
        has_missing_unit = any(obs.canonical_unit is None for obs in non_missing_obs)
        if canon_units and has_missing_unit:
            _add_non_comparable("missing_unit")
            continue
        if not canon_units and not _is_dimensionless_analyte(canon_key):
            _add_non_comparable("missing_unit")
            continue
        if len(canon_units) > 1:
            _add_non_comparable("incompatible_units", " vs ".join(units_observed))
            continue

        # 7. Verified laboratory report dates required on >= 2 numeric observations for chronological order
        verified_numeric_obs = [
            obs for obs in non_missing_obs if obs.report.date_status == "verified" and obs.report.report_date_iso
        ]
        if len(verified_numeric_obs) < 2:
            _add_non_comparable("missing_report_date")
            continue

        # Comparable across verified chronological endpoints
        verified_numeric_obs.sort(key=lambda o: (o.report.report_date_iso or "", o.report.uploaded_at))
        prev_obs = verified_numeric_obs[0]
        latest_obs = verified_numeric_obs[-1]

        assert prev_obs.numeric_decimal is not None and latest_obs.numeric_decimal is not None
        abs_delta = latest_obs.numeric_decimal - prev_obs.numeric_decimal
        direction = (
            "increased" if abs_delta > 0 else ("decreased" if abs_delta < 0 else "unchanged")
        )
        abs_display = _format_signed_decimal(abs_delta)

        pct_val: float | None = None
        pct_display: str | None = None
        pct_unavailable_reason: str | None = None
        if prev_obs.numeric_decimal == Decimal("0"):
            pct_unavailable_reason = "baseline_zero"
        else:
            pct_dec = (abs_delta / abs(prev_obs.numeric_decimal)) * Decimal("100")
            pct_rounded = pct_dec.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            pct_val = float(pct_rounded)
            pct_display = f"{'+' if pct_rounded > 0 else ''}{pct_rounded}%"

        chosen_unit = latest_obs.display_unit or prev_obs.display_unit
        ref_compatible, ref_band = _check_verified_reference_band(
            verified_numeric_obs, chosen_unit
        )

        # Build complete per-selected-report timeline series (inserting explicit missing placeholders if absent)
        obs_by_rep_id = {obs.report.report_id: obs for obs in obs_list}
        timeline_points: list[TimelineObservationPoint] = []
        has_missing_reports = False
        has_missing_dates = any(r.summary.date_status != "verified" for r in loaded_reports)

        for rep in loaded_reports:
            matched_obs = obs_by_rep_id.get(rep.summary.report_id)
            if matched_obs is not None:
                timeline_points.append(_to_point(matched_obs))
            else:
                has_missing_reports = True
                timeline_points.append(
                    TimelineObservationPoint(
                        report_id=rep.summary.report_id,
                        filename=rep.summary.filename,
                        report_date_iso=rep.summary.report_date_iso,
                        report_date_display=rep.summary.report_date_display,
                        date_status=rep.summary.date_status,
                        uploaded_at=rep.summary.uploaded_at,
                        original_parameter_name=param_display,
                        raw_value=None,
                        numeric_value=None,
                        unit=chosen_unit,
                        canonical_unit=prev_obs.canonical_unit,
                        reference_range=None,
                        abnormal_flag=None,
                        classification="missing_value",
                        extraction_status="complete",
                        methodology=None,
                        specimen_context=prev_obs.specimen_context,
                        is_numeric=False,
                        is_plottable=False,
                        missing_in_report=True,
                    )
                )

        change_summary = _build_change_summary(
            language=language,
            parameter_name=param_display,
            prev_val=prev_obs.record.value or _fmt_num(prev_obs.numeric_decimal),
            prev_date=prev_obs.report.report_date_display,
            latest_val=latest_obs.record.value or _fmt_num(latest_obs.numeric_decimal),
            latest_date=latest_obs.report.report_date_display,
            unit=chosen_unit,
            abs_display=abs_display,
            pct_display=pct_display,
            direction=direction,
            ref_compatible=ref_compatible,
        )

        specimen_final = next(iter(known_specimens), "unknown")
        comparable_items.append(
            ComparableParameterComparison(
                comparison_id=comparison_id,
                canonical_key=canon_key,
                parameter_name=param_display,
                unit=chosen_unit,
                specimen_context=specimen_final,
                panel_group=_group_for_parameter(param_display),
                previous_report_id=prev_obs.report.report_id,
                previous_filename=prev_obs.report.filename,
                previous_date_display=prev_obs.report.report_date_display,
                previous_date_status=prev_obs.report.date_status,
                previous_value=prev_obs.record.value or _fmt_num(prev_obs.numeric_decimal),
                previous_numeric=float(prev_obs.numeric_decimal),
                previous_reference_range=prev_obs.record.reference_range,
                previous_flag=prev_obs.normalized_flag,
                previous_classification=prev_obs.classification,
                latest_report_id=latest_obs.report.report_id,
                latest_filename=latest_obs.report.filename,
                latest_date_display=latest_obs.report.report_date_display,
                latest_date_status=latest_obs.report.date_status,
                latest_value=latest_obs.record.value or _fmt_num(latest_obs.numeric_decimal),
                latest_numeric=float(latest_obs.numeric_decimal),
                latest_reference_range=latest_obs.record.reference_range,
                latest_flag=latest_obs.normalized_flag,
                latest_classification=latest_obs.classification,
                absolute_change=float(abs_delta),
                absolute_change_display=abs_display,
                percent_change=pct_val,
                percent_change_display=pct_display,
                percent_change_unavailable_reason=pct_unavailable_reason,
                direction=direction,  # type: ignore[arg-type]
                reference_intervals_compatible=ref_compatible,
                verified_reference_band=ref_band,
                observation_count=len(obs_list),
                plottable_count=sum(1 for pt in timeline_points if pt.is_plottable),
                has_missing_dates=has_missing_dates,
                has_missing_reports=has_missing_reports,
                change_summary=change_summary,
                observations=timeline_points,
            )
        )

    comparable_items.sort(key=lambda item: (item.panel_group or "zzz", item.parameter_name.lower()))
    non_comparable_items.sort(key=lambda item: item.parameter_name.lower())

    verified_rep_count = sum(1 for r in loaded_reports if r.summary.date_status == "verified")
    unverified_rep_count = len(loaded_reports) - verified_rep_count

    summary = TimelineComparisonSummary(
        total_reports_selected=len(loaded_reports),
        comparable_count=len(comparable_items),
        not_comparable_count=len(non_comparable_items),
        increased_count=sum(1 for c in comparable_items if c.direction == "increased"),
        decreased_count=sum(1 for c in comparable_items if c.direction == "decreased"),
        unchanged_count=sum(1 for c in comparable_items if c.direction == "unchanged"),
        verified_date_report_count=verified_rep_count,
        missing_or_ambiguous_date_report_count=unverified_rep_count,
    )

    disclaimer = _LOCALIZED_EDUCATIONAL_DISCLAIMERS.get(language, EDUCATIONAL_DISCLAIMER)
    overview = _build_deterministic_overview(
        language=language,
        reports_count=len(loaded_reports),
        comparable_count=len(comparable_items),
        not_comparable_count=len(non_comparable_items),
        verified_date_count=verified_rep_count,
        unverified_date_count=unverified_rep_count,
    )

    return TimelineCompareResponse(
        reports=[r.summary for r in loaded_reports],
        summary=summary,
        comparable_parameters=comparable_items,
        not_comparable_parameters=non_comparable_items,
        deterministic_overview=overview,
        disclaimer=disclaimer,
    )


def _deterministic_timeline_explanation(
    comparison: TimelineCompareResponse,
    language: ExplanationLanguage,
) -> TimelineExplainResponse:
    highlights = [item.change_summary for item in comparison.comparable_parameters[:8]]
    if not highlights and comparison.not_comparable_parameters:
        highlights = [
            f"{item.parameter_name}: {item.reason_summary}"
            for item in comparison.not_comparable_parameters[:5]
        ]

    return TimelineExplainResponse(
        summary=comparison.deterministic_overview,
        highlights=highlights,
        provider_used="local_deterministic",
        model_used="deterministic-timeline-v1",
        is_deterministic_fallback=True,
        disclaimer=comparison.disclaimer,
    )


def _collect_allowed_numbers(comparison: TimelineCompareResponse) -> set[str]:
    text_chunks: list[str] = [comparison.deterministic_overview]
    text_chunks.extend(
        filter(
            None,
            [
                str(comparison.summary.total_reports_selected),
                str(comparison.summary.comparable_count),
                str(comparison.summary.not_comparable_count),
                str(comparison.summary.increased_count),
                str(comparison.summary.decreased_count),
                str(comparison.summary.unchanged_count),
            ],
        )
    )
    for rep in comparison.reports:
        text_chunks.append(rep.report_date_display or "")
        text_chunks.append(rep.report_date_iso or "")
    for comp in comparison.comparable_parameters:
        text_chunks.extend(
            [
                comp.previous_value,
                comp.latest_value,
                comp.absolute_change_display,
                comp.percent_change_display or "",
                comp.previous_reference_range or "",
                comp.latest_reference_range or "",
                comp.previous_date_display or "",
                comp.latest_date_display or "",
                comp.change_summary,
            ]
        )
        for pt in comp.observations:
            text_chunks.extend(
                [
                    pt.raw_value or "",
                    pt.report_date_display or "",
                    pt.reference_range or "",
                ]
            )
    allowed: set[str] = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"}
    for chunk in text_chunks:
        for num in re.findall(r"\d+(?:\.\d+)?", chunk):
            allowed.add(num.lstrip("0") or "0")
            allowed.add(num)
    return allowed


def _validate_timeline_ai_output(
    raw_text: str,
    comparison: TimelineCompareResponse,
    language: ExplanationLanguage,
) -> tuple[str, list[str]]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE).strip()

    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("Timeline AI response root must be JSON object.")
    summary = parsed.get("summary")
    highlights = parsed.get("highlights")
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Timeline AI response lacked summary.")
    if not isinstance(highlights, list) or not all(isinstance(h, str) for h in highlights):
        raise ValueError("Timeline AI response lacked highlights list.")

    clean_summary = normalize_inline_text(summary)[:1200]
    clean_highlights = [normalize_inline_text(h)[:400] for h in highlights if normalize_inline_text(h)][:8]
    combined = " ".join([clean_summary, *clean_highlights])

    _check_safety_text([clean_summary, *clean_highlights])
    if _COMPARATIVE_UNSAFE_CLAIMS_RE.search(combined):
        raise ValueError("Timeline AI response violated medical safety neutrality constraints.")

    if language in {"hi", "gu"}:
        if not has_requested_language_script(combined, language):
            raise ValueError("Timeline AI response did not match requested language script.")
        allowed_terms = [
            term
            for c in comparison.comparable_parameters
            for term in (c.parameter_name, c.unit, c.previous_value, c.latest_value)
            if term
        ]
        _validate_requested_language(clean_summary, "summary", language, allowed_terms=allowed_terms)

    allowed_numbers = _collect_allowed_numbers(comparison)
    for found_num in re.findall(r"\d+(?:\.\d+)?", combined):
        normalized_num = found_num.lstrip("0") or "0"
        if found_num not in allowed_numbers and normalized_num not in allowed_numbers:
            raise ValueError(f"Timeline AI response included unverified number '{found_num}'.")

    return clean_summary, clean_highlights


def _build_timeline_ai_prompt(
    comparison: TimelineCompareResponse,
    language: ExplanationLanguage,
) -> tuple[str, str]:
    lang_label = {"en": "English", "hi": "Hindi (Devanagari script)", "gu": "Gujarati (Gujarati script)"}[language]
    system_prompt = (
        "You are Hermeneus, a medically cautious health-literacy assistant. "
        "Summarize laboratory parameter changes across verified uploaded reports.\n"
        "STRICT RULES:\n"
        "1. Use ONLY the verified numbers, units, dates, flags, and reference intervals provided in the JSON input.\n"
        "2. NEVER diagnose diseases, predict health conditions, recommend treatments, or invent reasons for changes.\n"
        "3. NEVER call a numeric increase or decrease an 'improvement', 'worsening', 'recovery', or 'deterioration'.\n"
        f"4. Respond strictly in {lang_label} as valid JSON with keys: "
        '{"summary": "<2-3 neutral sentences>", "highlights": ["<bullet 1>", ...]}.'
    )
    compact_payload = {
        "reports": [
            {
                "filename": r.filename,
                "date": r.report_date_display,
                "date_status": r.date_status,
            }
            for r in comparison.reports
        ],
        "summary_counts": comparison.summary.model_dump(),
        "comparable_parameters": [
            {
                "parameter": c.parameter_name,
                "unit": c.unit,
                "previous_value": c.previous_value,
                "previous_date": c.previous_date_display,
                "previous_flag": c.previous_flag,
                "latest_value": c.latest_value,
                "latest_date": c.latest_date_display,
                "latest_flag": c.latest_flag,
                "absolute_change": c.absolute_change_display,
                "percent_change": c.percent_change_display,
                "direction": c.direction,
                "reference_intervals_compatible": c.reference_intervals_compatible,
                "previous_reference_range": c.previous_reference_range,
                "latest_reference_range": c.latest_reference_range,
            }
            for c in comparison.comparable_parameters[:15]
        ],
        "not_comparable_parameters": [
            {"parameter": n.parameter_name, "reason": n.reason_summary}
            for n in comparison.not_comparable_parameters[:10]
        ],
    }
    return system_prompt, json.dumps(compact_payload, ensure_ascii=False)


async def _call_provider_for_timeline(
    provider: BaseAIProvider,
    system_prompt: str,
    user_prompt: str,
) -> str:
    if isinstance(provider, GeminiProvider):
        url = (
            f"{provider._base_url.rstrip('/')}/models/"
            f"{provider.model}:generateContent"
        )
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": provider._api_key,
        }
        payload: dict[str, Any] = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": 0.15,
                "topP": 0.9,
                "maxOutputTokens": 1200,
                "responseMimeType": "application/json",
            },
        }
        data = await _provider_post_json(url=url, headers=headers, json_body=payload)
        return str(data["candidates"][0]["content"]["parts"][0]["text"])

    if isinstance(provider, SarvamProvider):
        url = f"{SARVAM_BASE_URL.rstrip('/')}/v2/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "api-subscription-key": provider._api_key,
        }
        body: dict[str, Any] = {
            "model": provider.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.15,
            "top_p": 0.9,
            "max_tokens": 1200,
            "stream": False,
        }
        if "sarvam-105b" in provider.model.lower():
            body["reasoning_effort"] = "none"
        data = await _provider_post_json(url=url, headers=headers, json_body=body)
        return str(data["choices"][0]["message"]["content"])

    if isinstance(provider, OpenAICompatibleProvider):
        url = f"{provider._base_url.rstrip('/')}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {provider._api_key}",
            **provider._extra_headers,
        }
        body = {
            "model": provider.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.15,
            "top_p": 0.9,
            "max_tokens": 1200,
        }
        if provider._use_json_response_format:
            body["response_format"] = {"type": "json_object"}
        data = await _provider_post_json(url=url, headers=headers, json_body=body)
        return str(data["choices"][0]["message"]["content"])

    raise ProviderCallError("unsupported", f"Unsupported provider {provider.name}")


async def explain_timeline_comparison(
    *,
    user_id: str,
    report_ids: list[str],
    language: ExplanationLanguage = "en",
) -> TimelineExplainResponse:
    """Generate a medically neutral, strictly grounded explanation of report comparison changes."""
    comparison = compare_user_reports(
        user_id=user_id,
        report_ids=report_ids,
        language=language,
    )
    fallback = _deterministic_timeline_explanation(comparison, language)
    if not comparison.comparable_parameters:
        return fallback

    system_prompt, user_prompt = _build_timeline_ai_prompt(comparison, language)
    for provider in build_configured_providers():
        if provider.name == "local_deterministic" or not provider.enabled or not provider.configured:
            continue
        if TELEMETRY_REGISTRY.cooldown_remaining(provider.name) > 0:
            continue
        try:
            raw_text = await _call_provider_for_timeline(provider, system_prompt, user_prompt)
            summary, highlights = _validate_timeline_ai_output(raw_text, comparison, language)
            return TimelineExplainResponse(
                summary=summary,
                highlights=highlights,
                provider_used=provider.name,
                model_used=provider.model,
                is_deterministic_fallback=False,
                disclaimer=comparison.disclaimer,
            )
        except Exception as exc:
            logger.warning(
                "Timeline AI summary failed/rejected for provider=%s: %s",
                provider.name,
                exc,
            )
            continue

    return fallback
