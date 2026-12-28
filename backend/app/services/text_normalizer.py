"""Normalization utilities preserving original text while cleaning whitespace and layout noise."""

from dataclasses import dataclass
import re

_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\ufeff\u00ad]")
_MULTI_SPACE_RE = re.compile(r"[ \t\u00a0\u2009\u202f]+")

_BLANK_TOKENS = {
    "",
    "-",
    "--",
    "---",
    "—",
    "–",
    "(blank)",
    "blank",
}
_PENDING_TOKENS = {
    "pending",
    "(pending)",
    "awaited",
    "in progress",
    "to follow",
}
_NOT_PROVIDED_TOKENS = {
    "not listed",
    "not listed in report",
    "not provided",
    "not reported",
    "not done",
    "not performed",
    "not tested",
    "test cancelled",
    "cancelled",
    "canceled",
}
_UNAVAILABLE_TOKENS = {
    "not available",
    "unavailable",
    "qns",
    "quantity not sufficient",
    "sample rejected",
    "hemolyzed",
    "insufficient",
}
_NA_TOKENS = {
    "n/a",
    "na",
    "null",
    "not applicable",
}
_PLACEHOLDER_TOKEN_RE = re.compile(
    r"^(?:_{2,}|<\s*_{2,}\s*>|\[\s*(?:blank|pending|tbd|enter[^]]*|value)\s*\]|tbd|xx/xx/xxxx)$",
    re.IGNORECASE,
)

# Preserve qualitative clinical negatives such as "none", "nil", "negative", "0", "not detected"!
_NULL_TOKENS = (
    _BLANK_TOKENS
    | _PENDING_TOKENS
    | _NOT_PROVIDED_TOKENS
    | _UNAVAILABLE_TOKENS
    | _NA_TOKENS
)

HEADER_SYNONYMS: dict[str, set[str]] = {
    "parameter": {
        "parameter",
        "parameter name",
        "parameters",
        "test",
        "test name",
        "tests",
        "test description",
        "test parameter",
        "parameter / test",
        "investigation",
        "investigations",
        "analyte",
        "analytes",
        "analyte name",
        "component",
        "components",
        "electrolyte",
        "electrolytes",
        "property",
        "properties",
        "examination",
        "description",
        "lab test",
        "assay",
        "biomarker",
        "panel / test",
    },
    "value": {
        "value",
        "values",
        "obs value",
        "observed value",
        "observed values",
        "reported value",
        "observed result",
        "measured result",
        "test result",
        "test value",
        "lab value",
        "lab result",
        "measurement",
        "result",
        "results",
        "observed",
        "finding",
        "findings",
        "reading",
        "measured value",
    },
    "unit": {
        "unit",
        "units",
        "unit(s)",
        "uom",
        "measurement unit",
        "unit of measure",
        "units of measurement",
    },
    "reference_range": {
        "reference range",
        "laboratory reference range",
        "lab reference range",
        "biological reference range",
        "normal reference range",
        "biological ref. range",
        "biological ref range",
        "biological ref interval",
        "biological ref. interval",
        "bio ref range",
        "bio. ref. range",
        "ref range",
        "ref. range",
        "normal range",
        "reference interval",
        "biological reference interval",
        "bio. ref. interval",
        "bio ref interval",
        "bio ref. interval",
        "bio ref",
        "ref interval",
        "ref. interval",
        "reference",
        "reference values",
        "ref values",
        "range",
        "normal values",
        "normal limits",
        "expected range",
        "expected description",
        "expected",
        "reference description",
        "desirable range",
    },
    "result_flag": {
        "status",
        "flag",
        "flags",
        "result flag",
        "abnormal flag",
        "alert flag",
        "flag / status",
        "h/l",
        "alert",
        "indicator",
        "interpretation",
    },
    "remarks": {
        "remark",
        "remarks",
        "comment",
        "comments",
        "lab comment",
        "lab comments",
        "note",
        "notes",
    },
    "method": {
        "method",
        "methodology",
        "technique",
    },
    "serial_number": {
        "s no",
        "s. no",
        "s. no.",
        "s.no",
        "sr no",
        "sr. no",
        "sr. no.",
        "sl no",
        "sl. no",
        "sl. no.",
        "serial no",
        "serial number",
        "no",
        "no.",
        "#",
    },
    "antibiotic": {
        "antibiotic",
        "antibiotics",
        "antibiotic name",
        "antimicrobial",
        "antimicrobial agent",
        "drug",
        "drug name",
        "agent",
    },
    "mic": {
        "mic",
        "mic value",
        "minimum inhibitory concentration",
    },
    "sensitivity": {
        "sensitivity",
        "susceptibility",
        "sensitivity result",
        "susceptibility result",
        "zone",
        "zone size",
        "zone of inhibition",
        "s/i/r",
        "r/i/s",
        "s i r",
        "r i s",
    },
}


@dataclass(slots=True)
class NormalizedLine:
    original: str
    normalized: str


def normalize_inline_text(text: str) -> str:
    """Clean unusual Unicode spaces, tabs, and line breaks into single spaces."""
    if not text:
        return ""
    cleaned = _ZERO_WIDTH_RE.sub("", text)
    cleaned = cleaned.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    cleaned = _MULTI_SPACE_RE.sub(" ", cleaned)
    return cleaned.strip()


def normalize_multiline_block(text: str) -> list[NormalizedLine]:
    """Normalize each physical line inside a paragraph or cell while preserving line boundaries and raw tabs."""
    if not text:
        return []
    lines: list[NormalizedLine] = []
    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        cleaned_raw = _ZERO_WIDTH_RE.sub("", raw_line).strip()
        norm = normalize_inline_text(raw_line)
        if norm:
            lines.append(NormalizedLine(original=cleaned_raw, normalized=norm))
    return lines


def strip_list_prefix(text: str) -> str:
    """Strip common bullet or list numbering prefixes (e.g., '• ', '- ', '1. ', '1) ')."""
    if not text:
        return ""
    return re.sub(r"^\s*(?:[•▪◦‣–—\-*]|\d+[.)])\s+", "", text).strip()


def classify_missing_token(raw: str | None) -> str | None:
    """
    Distinguish explicit missing/unavailable/placeholder notations from real clinical values (e.g. '0', 'None', 'Negative').

    Returns one of: 'blank', 'pending', 'not_provided', 'unavailable', 'placeholder', 'not_applicable', or None if present.
    """
    if raw is None:
        return "blank"
    norm = normalize_inline_text(raw)
    low = norm.lower()
    if low in _BLANK_TOKENS:
        return "blank"
    if _PLACEHOLDER_TOKEN_RE.match(norm):
        return "placeholder"
    if low in _PENDING_TOKENS:
        return "pending"
    if low in _NOT_PROVIDED_TOKENS:
        return "not_provided"
    if low in _UNAVAILABLE_TOKENS:
        return "unavailable"
    if low in _NA_TOKENS:
        return "not_applicable"
    return None


def normalize_optional_value(raw: str | None) -> str | None:
    """Return normalized string or None when the token explicitly denotes a missing/placeholder value."""
    if raw is None:
        return None
    if classify_missing_token(raw) is not None:
        return None
    return normalize_inline_text(raw)


def normalize_header_token(cell_text: str) -> str:
    """Normalize a table header cell cleanly across dots, underscores, slashes, and parenthetical notes."""
    norm = normalize_inline_text(cell_text).lower().rstrip(":")
    norm = re.sub(r"\s*\([^)]*\)\s*$", "", norm).strip()
    norm = re.sub(r"[._/]+", " ", norm)
    norm = re.sub(r"\s+", " ", norm).strip()
    return norm


def canonicalize_unit_for_compare(unit: str | None) -> str:
    """Return a canonical lowercase key for comparing compatible units across sources."""
    if not unit:
        return ""
    cleaned = normalize_inline_text(unit).lower()
    cleaned = cleaned.replace("μ", "u").replace("µ", "u").replace("mc", "u")
    cleaned = re.sub(r"\s+", "", cleaned)
    return cleaned


def _match_single_header_token(raw_norm: str) -> str | None:
    token = normalize_header_token(raw_norm)
    if not token:
        return None
    compact = token.replace(" ", "")
    for role, synonyms in HEADER_SYNONYMS.items():
        if raw_norm in synonyms or token in synonyms:
            return role
        if compact in {s.replace(" ", "").replace(".", "") for s in synonyms}:
            return role
    return None


def match_header_role(cell_text: str) -> str | None:
    """Map a header cell to a canonical column role via normalized synonym & slash-compound matching."""
    if not cell_text or "\n" in cell_text or len(cell_text) > 64:
        return None
    raw_norm = normalize_inline_text(cell_text).lower().rstrip(":")
    if ":" in raw_norm:
        return None
    token = normalize_header_token(cell_text)
    if not token or len(token.split()) > 6:
        return None

    direct = _match_single_header_token(raw_norm)
    if direct is not None:
        return direct

    # Support compound slash headers (e.g. "TEST / COMPONENT", "Unit / notation", "Reference / expected description")
    if "/" in raw_norm:
        without_paren = re.sub(r"\s*\([^)]*\)\s*$", "", raw_norm).strip()
        parts = [p.strip() for p in without_paren.split("/") if p.strip()]
        for part in parts:
            role = _match_single_header_token(part)
            if role is not None:
                return role
        # Fallback to first word of first part when slash separates descriptor (e.g. "Reference / expected description")
        for part in parts:
            first_word = part.split()[0] if part.split() else ""
            if first_word:
                role = _match_single_header_token(first_word)
                if role is not None:
                    return role
    return None


def is_repeated_header_row(row_texts: list[str], header_texts: list[str] | None) -> bool:
    """Detect repeated table header rows across page breaks."""
    if not header_texts:
        return False
    norm_row = [normalize_header_token(c) for c in row_texts if normalize_inline_text(c)]
    norm_hdr = [normalize_header_token(c) for c in header_texts if normalize_inline_text(c)]
    if not norm_row or not norm_hdr:
        return False
    if norm_row == norm_hdr:
        return True
    matched_roles = sum(
        1
        for c in row_texts
        if match_header_role(c)
        in {
            "parameter",
            "value",
            "unit",
            "reference_range",
            "serial_number",
            "antibiotic",
            "sensitivity",
        }
    )
    return matched_roles >= 2 and len(norm_row) == len(norm_hdr)


def normalize_document_text(extracted_text: str) -> str:
    """Produce a normalized version of the full extracted text without altering the original."""
    lines = normalize_multiline_block(extracted_text)
    return "\n".join(line.normalized for line in lines)
