"""Generalized parser for clinical laboratory values, units, flags, ranges, and explicit missing notations."""

import re
from app.services.metadata_classifier import is_metadata_label
from app.services.text_normalizer import (
    classify_missing_token,
    normalize_inline_text,
    normalize_multiline_block,
    normalize_optional_value,
)

QUALITATIVE_RESULT_TOKENS = {
    "positive",
    "negative",
    "reactive",
    "non-reactive",
    "non reactive",
    "detected",
    "not detected",
    "undetected",
    "present",
    "absent",
    "trace",
    "traces",
    "nil",
    "none",
    "none seen",
    "not seen",
    "clear",
    "turbid",
    "slightly turbid",
    "slightly hazy",
    "cloudy",
    "hazy",
    "straw",
    "yellow",
    "pale yellow",
    "amber",
    "colorless",
    "normal",
    "abnormal",
    "borderline",
    "indeterminate",
    "equivocal",
    "weakly positive",
    "strongly positive",
    "pass",
    "fail",
    "rare",
    "few",
    "occasional",
    "moderate",
    "many",
    "numerous",
    "plenty",
    "observed",
    "growth detected",
    "no growth",
}

FLAG_TOKENS = {
    "high",
    "low",
    "h",
    "l",
    "hh",
    "ll",
    "h*",
    "l*",
    "critical",
    "critical high",
    "critical low",
    "panic high",
    "panic low",
    "abnormal",
    "normal",
    "within range",
    "borderline",
    "borderline high",
    "borderline low",
    "elevated",
    "decreased",
    "out of range",
    "↑",
    "↓",
}

BARE_UNIT_TOKENS = {
    "fl",
    "pg",
    "iu",
    "u",
    "l",
    "dl",
    "ml",
    "ul",
    "µl",
    "μl",
    "g",
    "mg",
    "ug",
    "µg",
    "μg",
    "ng",
    "mmol",
    "umol",
    "µmol",
    "μmol",
    "pmol",
    "nmol",
    "meq",
    "sec",
    "secs",
    "seconds",
    "min",
    "mins",
    "hr",
    "hrs",
    "mm",
    "mmhg",
    "kpa",
    "mosm",
    "ratio",
    "unit",
    "units",
    "copies",
    "titer",
    "titre",
    "ph",
    "osm",
    "eu",
    "au",
    "percent",
    "%",
}

_NUMBER_CORE = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][+-]?\d+)?"
_COMP_OP = r"(?:<=|>=|[<>≤≥~])"

_NUMERIC_OR_COMP_RE = re.compile(
    rf"^{_COMP_OP}?\s*[-+]?{_NUMBER_CORE}(?:\s*[-–—]\s*{_NUMBER_CORE})?$"
)

_TITER_OR_SEMIQUANT_RE = re.compile(
    r"^(?:(?:<=|>=|[<>≤≥])\s*)?(?:1\s*:\s*\d+|(?:\d\s*\+|\+{1,4}|\+/-))$"
)

_STANDALONE_SCI_VALUE_RE = re.compile(
    rf"^{_COMP_OP}?\s*[-+]?{_NUMBER_CORE}\s*[x×*]\s*10(?:\^\d+|[³⁶⁹²⁰¹⁴⁵⁷⁸]+)$",
    re.IGNORECASE,
)

# Supports leading slash units (/uL, / HPF, /µL), scientific exponent units (10^6/µL),
# symbols (%, °C), bare unit words (percent, ratio), and multi-part ratios (mg/dL, mL/min/1.73 m², cells/cu mm).
UNIT_PATTERN = (
    r"(?:(?:[x×*]\s*)?10(?:\^[-+]?\d+|[³⁶⁹²⁰¹⁴⁵⁷⁸]?)\s*/\s*[A-Za-zµμ][A-Za-z0-9/µμ³²]*(?:\s+(?:cu\.?\s*mm|mm3|mm³|cumm))?"
    r"|/\s*[A-Za-zµμ][A-Za-z0-9/µμ³²\-]*(?:\s+(?:cu\.?\s*mm|mm3|mm³|cumm))?"
    r"|[A-Za-z%µμ°][A-Za-z0-9/%µμ.*^°³²\-]*(?:\s*/\s*[A-Za-z0-9µμ³².*]+)*(?:\s+(?:cu\.?\s*mm|mm3|mm³|cumm|m²|m2))?)"
)

_VALUE_WITH_UNIT_RE = re.compile(
    rf"^\s*({_COMP_OP}?\s*[-+]?{_NUMBER_CORE}(?:\s*[-–]\s*{_NUMBER_CORE})?)\s*({UNIT_PATTERN})\s*$"
)

_TRAILING_INLINE_FLAG_RE = re.compile(
    r"(?:\s*(?:\(|\[)\s*(critical\s+high|critical\s+low|borderline\s+high|borderline\s+low|high|low|hh|ll|h\*?|l\*?|critical|abnormal|borderline|normal|↑|↓)\s*(?:\)|\])"
    r"|\s+(critical\s+high|critical\s+low|borderline\s+high|borderline\s+low|high|low|hh|ll|h\*|l\*|h|l|critical|abnormal|borderline|↑|↓)\s*\*?"
    r"|\s*(\*))\s*\.?\s*$",
    re.IGNORECASE,
)

_SEPARATE_RANGE_SENTENCE_RE = re.compile(
    r"^\s*(?:the\s+)?(?:laboratory\s+|lab\s+|normal\s+|biological\s+)?(?:reference\s*(?:range|interval|values?|limits?)|normal\s*(?:range|limits?|values?)|ref\.?\s*(?:range|interval))\b(?:\s+for\s+(?P<for_param>[^:]+?))?(?:\s+printed\b[^:]*?)?\s*(?::|\bis\b|\bof\b|-)\s*(?P<range>.+?)\s*$",
    re.IGNORECASE,
)

_INLINE_RANGE_LABELED_RE = re.compile(
    r"(?:\(|\[)?\s*(?:ref(?:erence)?(?:\s*(?:range|interval))?|normal(?:\s*(?:range|limits?|values?))?|expected(?:\s*(?:range|description|values?))?|bio(?:logical)?\.?\s*ref(?:erence)?(?:\s*interval)?)\s*[:\-]?\s*([^)\]|]+)\s*(?:\)|\])?",
    re.IGNORECASE,
)

_TRAILING_PAREN_RANGE_RE = re.compile(
    r"(?:\(|\[)\s*([^)\]]+)\s*(?:\)|\])\s*\.?\s*$"
)

_PIPE_REF_RE = re.compile(
    r"\|\s*(?:ref(?:erence)?(?:\s*(?:range|interval))?|normal(?:\s*range)?)\s*[:\-]?\s*(.+)$",
    re.IGNORECASE,
)

_SUBLINE_FIELD_RE = re.compile(
    r"^\s*(?P<label>observed\s*value|reported\s*value|observed\s*result|result\s*flag|abnormal\s*flag|result|value|unit|units|reference\s*range|reference\s*interval|normal\s*range|ref\.?\s*range|ref\.?\s*interval|bio\.?\s*ref\.?\s*interval|flag|status|remarks?)\s*[:\-]\s*(?P<val>.+?)\s*$",
    re.IGNORECASE,
)

_STOPWORD_UNITS = {
    "of",
    "to",
    "and",
    "or",
    "in",
    "by",
    "for",
    "at",
    "on",
    "the",
    "a",
    "an",
    "as",
    "is",
    "was",
    "with",
    "from",
    "per",
    "x",
}

_EXP_START_RE = re.compile(r"^[eE][+-]?\d+$")


def is_qualitative_result(text: str | None) -> bool:
    if not text:
        return False
    norm = normalize_inline_text(text).rstrip(".;").strip().lower()
    if norm in QUALITATIVE_RESULT_TOKENS:
        return True
    if _TITER_OR_SEMIQUANT_RE.match(norm):
        return True
    # Semi-quantitative microscopy descriptions such as "calcium oxalate — few"
    if len(norm.split()) <= 6 and re.match(
        r"^[a-z0-9\s/()\-—]+?\s*(?:—|-|,)\s*(?:few|rare|occasional|moderate|many|numerous|present|absent|seen|not seen|negative|positive|trace)$",
        norm,
    ):
        return True
    return False


def is_flag_token(text: str | None) -> bool:
    if not text:
        return False
    norm = normalize_inline_text(text).rstrip(".;").strip().lower()
    return norm in FLAG_TOKENS


def is_plausible_result_value(text: str | None) -> bool:
    if not text:
        return False
    norm = normalize_inline_text(text).rstrip(".;").strip()
    if _NUMERIC_OR_COMP_RE.match(norm):
        return True
    if _TITER_OR_SEMIQUANT_RE.match(norm):
        return True
    if _STANDALONE_SCI_VALUE_RE.match(norm):
        return True
    if _VALUE_WITH_UNIT_RE.match(norm):
        _, u_part = split_value_and_unit(norm)
        if u_part is not None:
            return True
    if is_qualitative_result(norm):
        return True
    return False


def is_plausible_range(text: str | None) -> bool:
    if not text:
        return False
    norm = normalize_inline_text(text).rstrip(".").strip()
    if re.search(r"\d\s*(?:[-–—]|\bto\b)\s*[-+]?\s*\d", norm, re.IGNORECASE):
        return True
    if re.search(r"(?:<=|>=|[<>≤≥])\s*[-+]?\s*\d+(?:[.,]\d+)?", norm):
        return True
    if re.search(r"\b(?:less\s+than|greater\s+than|under|below|above|at\s+least|at\s+most)\s+\d+(?:[.,]\d+)?", norm, re.IGNORECASE):
        return True
    if norm.lower() in {
        "negative",
        "non-reactive",
        "non reactive",
        "absent",
        "nil",
        "none",
        "normal",
        "not detected",
        "not seen",
        "none seen",
        "clear",
        "pale yellow",
        "yellow",
        "straw",
    }:
        return True
    return False


def is_strict_interval_range(text: str | None) -> bool:
    """Return True when text clearly represents a reference interval (a - b or comparison cutoff)."""
    if not text:
        return False
    norm = normalize_inline_text(text)
    if re.search(r"\d\s*(?:[-–—]|\bto\b)\s*[-+]?\s*\d", norm, re.IGNORECASE):
        return True
    if re.search(r"(?:<=|>=|[<>≤≥])\s*[-+]?\s*\d+(?:[.,]\d+)?", norm):
        return True
    return False


def looks_like_unit_token(text: str | None) -> bool:
    norm = normalize_optional_value(text)
    if not norm or len(norm) > 28:
        return False
    if _NUMERIC_OR_COMP_RE.match(norm) or _STANDALONE_SCI_VALUE_RE.match(norm) or is_plausible_range(norm):
        return False
    if _TITER_OR_SEMIQUANT_RE.match(norm):
        return False
    lower = norm.lower()
    if lower in FLAG_TOKENS or lower in QUALITATIVE_RESULT_TOKENS or is_metadata_label(norm):
        return False
    if lower in _STOPWORD_UNITS:
        return False
    if any(ch in norm for ch in ("/", "%", "^", "µ", "μ", "°", "²", "³", "×")):
        return bool(re.match(rf"^{UNIT_PATTERN}$", norm))
    return lower in BARE_UNIT_TOKENS


def split_value_and_unit(raw_value: str | None) -> tuple[str | None, str | None]:
    cleaned = normalize_optional_value(raw_value)
    if cleaned is None:
        return None, None
    # Do not split standalone scientific numbers (1.25e6, 4.8x10^6) or titers (1:160, 2+)
    if _NUMERIC_OR_COMP_RE.match(cleaned) or _STANDALONE_SCI_VALUE_RE.match(cleaned) or _TITER_OR_SEMIQUANT_RE.match(cleaned):
        return cleaned, None

    match = _VALUE_WITH_UNIT_RE.match(cleaned)
    if not match:
        return cleaned, None
    val_part = normalize_inline_text(match.group(1))
    unit_part = normalize_inline_text(match.group(2)).rstrip(".,;:")
    if not unit_part or _EXP_START_RE.match(unit_part):
        return cleaned, None
    lower_u = unit_part.lower()
    if (
        lower_u in QUALITATIVE_RESULT_TOKENS
        or lower_u in FLAG_TOKENS
        or lower_u in _STOPWORD_UNITS
        or not looks_like_unit_token(unit_part)
    ):
        return cleaned, None
    return val_part, unit_part


def extract_inline_flag(raw_text: str | None) -> tuple[str | None, str | None]:
    """Extract an explicit trailing bracketed or whitespace-delimited result flag (e.g., '(High)', 'H', '*', '↑')."""
    if not raw_text:
        return raw_text, None
    match = _TRAILING_INLINE_FLAG_RE.search(raw_text)
    if not match:
        return raw_text, None
    prefix = raw_text[: match.start()].strip()
    if not prefix or not is_plausible_result_value(prefix):
        return raw_text, None
    raw_flag = match.group(1) or match.group(2) or match.group(3)
    flag = normalize_inline_text(raw_flag)
    return prefix, flag


def extract_inline_range_and_flag(
    raw_text: str,
    existing_range: str | None = None,
    existing_flag: str | None = None,
) -> tuple[str | None, str | None, str | None, bool, bool]:
    """
    Order-independently extract inline reference range and trailing flag from a result string.

    Handles both `145 mg/dL (High) (70 - 99)` and `145 mg/dL (70 - 99) (High)` as well as `| Ref: ...`.
    Returns `(remaining_text, ref_range, result_flag, range_inferred, flag_inferred)`.
    """
    rest = normalize_inline_text(raw_text)
    ref_range = existing_range
    result_flag = existing_flag
    range_inferred = False
    flag_inferred = False

    if ref_range is None:
        pipe_match = _PIPE_REF_RE.search(rest)
        if pipe_match:
            cand_r = normalize_optional_value(pipe_match.group(1))
            if cand_r:
                ref_range = cand_r
                range_inferred = True
                rest = rest[: pipe_match.start()].strip()

    # Iteratively peel trailing flag and trailing/labeled reference range in either order
    for _ in range(3):
        changed = False
        if result_flag is None and rest:
            flag_m = _TRAILING_INLINE_FLAG_RE.search(rest)
            if flag_m:
                prefix = rest[: flag_m.start()].strip()
                if prefix:
                    raw_f = flag_m.group(1) or flag_m.group(2) or flag_m.group(3)
                    cand_flag = normalize_inline_text(raw_f)
                    if is_plausible_result_value(prefix) or _INLINE_RANGE_LABELED_RE.search(prefix) or _TRAILING_PAREN_RANGE_RE.search(prefix):
                        result_flag = cand_flag
                        flag_inferred = True
                        rest = prefix
                        changed = True

        if ref_range is None and rest:
            labeled_m = _INLINE_RANGE_LABELED_RE.search(rest)
            if labeled_m:
                cand_r = normalize_optional_value(labeled_m.group(1))
                if cand_r and is_plausible_range(cand_r):
                    ref_range = cand_r
                    range_inferred = True
                    rest = (rest[: labeled_m.start()] + " " + rest[labeled_m.end() :]).strip()
                    changed = True
                    continue
            paren_m = _TRAILING_PAREN_RANGE_RE.search(rest)
            if paren_m:
                cand_r = normalize_optional_value(paren_m.group(1))
                if cand_r and is_plausible_range(cand_r):
                    ref_range = cand_r
                    range_inferred = True
                    rest = rest[: paren_m.start()].strip()
                    changed = True

        if not changed:
            break

    rem_clean = normalize_inline_text(rest) or None
    return rem_clean, ref_range, result_flag, range_inferred, flag_inferred


def parse_multiline_cell_details(raw_cell: str) -> dict[str, str | None]:
    """Parse explicit Value/Unit/Range/Flag sub-labels inside a multi-line table cell."""
    details: dict[str, str | None] = {}
    for sub in normalize_multiline_block(raw_cell):
        m = _SUBLINE_FIELD_RE.match(sub.normalized)
        if not m:
            continue
        lbl = m.group("label").lower()
        raw_val = m.group("val")
        val = normalize_optional_value(raw_val)
        if "flag" in lbl or "status" in lbl or "remark" in lbl:
            details["result_flag"] = val
        elif "unit" in lbl:
            details["unit"] = val
        elif "ref" in lbl or "normal" in lbl:
            details["reference_range"] = val
        else:
            details["value"] = val
            reason = classify_missing_token(raw_val)
            if reason:
                details["missing_reason"] = reason
    return details
