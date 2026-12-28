"""Generalized extractor for single-line, multi-line, stacked unlabeled, sentence, pseudo-table, and narrative paragraphs."""

from dataclasses import dataclass, field
import re
from app.schemas.report import (
    AntibioticSensitivityPanel,
    FieldConfidence,
    NarrativeFinding,
    NarrativeFindingStatus,
    ParameterSourceType,
    SourceLocation,
)
from app.services.clinical_value_parser import (
    _SEPARATE_RANGE_SENTENCE_RE,
    _SUBLINE_FIELD_RE,
    UNIT_PATTERN,
    extract_inline_flag,
    extract_inline_range_and_flag,
    is_flag_token,
    is_plausible_range,
    is_plausible_result_value,
    is_strict_interval_range,
    looks_like_unit_token,
    split_value_and_unit,
)
from app.services.docx_extractor import ExtractedParagraphItem
from app.services.extraction_models import CandidateRecord
from app.services.metadata_classifier import (
    CLINICAL_NARRATIVE_LABELS,
    MICROBIOLOGY_NARRATIVE_LABELS,
    classify_metadata_key,
    is_administrative_noise,
    is_instruction_or_protocol_boilerplate,
    is_likely_allcaps_banner,
    is_metadata_label,
    is_microbiology_section,
    is_narrative_section,
    is_section_heading,
    is_template_placeholder,
    looks_like_date_or_id_value,
    normalize_parameter_name,
)
from app.services.table_extractor import (
    extract_metadata_from_text,
    extract_single_table_grid,
)
from app.services.text_normalizer import (
    classify_missing_token,
    normalize_inline_text,
    normalize_multiline_block,
    normalize_optional_value,
    strip_list_prefix,
)

_SINGLE_LINE_KV_RE = re.compile(
    r"^\s*(?P<param>[A-Za-z0-9µμ][A-Za-z0-9\s()/%+\-&.,]{1,65}?)\s*(?::|=|\s+(?:-|–|—)\s+)\s*(?P<rest>.+?)\s*$"
)

_COMP_OP = r"(?:<=|>=|[<>≤≥~])"
_NUMBER_CORE = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][+-]?\d+)?"

_SENTENCE_MEASUREMENT_RE = re.compile(
    rf"^\s*(?P<param>[A-Za-z0-9µμ][A-Za-z0-9\s()/%+\-&]{{1,65}}?)\s+"
    r"(?:was\s+measured\s+at|measured\s+at|measured|was\s+reported\s+as|reported\s+as|was\s+found\s+to\s+be|level\s+is|level\s+was|value\s+is|result\s+is|is|was)\s+"
    rf"(?P<val_unit>{_COMP_OP}?\s*[-+]?{_NUMBER_CORE}(?:\s+{UNIT_PATTERN})?|positive|negative|reactive|non-reactive|detected|not\s+detected|nil|none)"
    r"(?:\s*(?:,?\s*(?:with\s+(?:a\s+)?(?:laboratory\s+|normal\s+)?(?:reference\s*(?:range|interval|values?|limits?)|normal\s*range)\s*(?:of|:)?\s*|(?:\(|\[)\s*(?:ref(?:erence)?(?:\s*(?:range|interval|values?|limits?))?|normal\s*range)\s*[:\-]?\s*))(?P<range>[^)\]]+?)(?:\.?\s*$|\)|\]))?",
    re.IGNORECASE,
)

_STANDALONE_FLAG_LINE_RE = re.compile(
    r"^\s*(?:(?:laboratory|lab|abnormal|result)\s+)?(?:flag|status)\s*[:\-]\s*(?P<flag>.+?)\.?\s*$",
    re.IGNORECASE,
)

_SEMI_REF_ATTR_RE = re.compile(
    r"^\s*(?:(?:the\s+)?(?:laboratory|lab|normal|bio(?:logical)?\.?)?\s*(?:reference\s*(?:range|interval|values?|limits?)|normal\s*(?:range|limits?|values?)|ref\.?\s*(?:range|interval)))\s*(?::|\bis\b|\bof\b|-)?\s*(?P<val>.+?)\.?\s*$",
    re.IGNORECASE,
)

_SEMI_FLAG_ATTR_RE = re.compile(
    r"^\s*(?:(?:laboratory|lab|abnormal|result)\s+)?(?:flag|status|remark)\s*(?::|is|-)?\s*(?P<val>.+?)\.?\s*$",
    re.IGNORECASE,
)

_NON_PARAM_NAMES = {
    "total",
    "sum",
    "subtotal",
    "flag",
    "reference range",
    "reference interval",
    "result",
    "value",
    "note",
    "comment",
    "comments",
}

_ABBREV_DOT_TOKENS = {
    "dr",
    "mr",
    "mrs",
    "ms",
    "prof",
    "sr",
    "jr",
    "st",
    "no",
    "ref",
    "bio",
    "fig",
    "vol",
    "est",
    "approx",
}


def _split_sentences_safe(text: str) -> list[str]:
    """Split a paragraph into sentences on terminal punctuation while preserving abbreviations (Dr., E. coli, No.)."""
    if not text:
        return []
    parts: list[str] = []
    start = 0
    for m in re.finditer(r"([.!?])\s+(?=[A-Z0-9])", text):
        punct_pos = m.start()
        prefix_slice = text[start:punct_pos]
        last_word_m = re.search(r"([A-Za-z]+)$", prefix_slice)
        if m.group(1) == "." and last_word_m:
            word = last_word_m.group(1)
            if word.lower() in _ABBREV_DOT_TOKENS:
                continue
            if len(word) == 1 and (punct_pos - len(word) == 0 or text[punct_pos - len(word) - 1].isspace()):
                continue
        seg = text[start : m.start() + 1].strip()
        if seg:
            parts.append(seg)
        start = m.end()
    tail = text[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def _split_top_level_clauses(line: str) -> list[str]:
    """Split multi-sentence or multi-analyte lines cleanly without disturbing pure narrative prose."""
    sents = _split_sentences_safe(line)
    # Keep pure non-labeled narrative prose intact (e.g. "Sterile after 48 Hours. Incubation at 37°C.")
    should_split = False
    if len(sents) >= 2:
        label_count = sum(1 for s in sents if re.match(r"^\s*[A-Za-z][A-Za-z0-9\s/()\-]{1,40}\s*:", s))
        if label_count >= 2:
            should_split = True
        elif any(
            _SINGLE_LINE_KV_RE.match(strip_list_prefix(s))
            or _SENTENCE_MEASUREMENT_RE.match(strip_list_prefix(s))
            or _SEPARATE_RANGE_SENTENCE_RE.match(s)
            or _STANDALONE_FLAG_LINE_RE.match(s)
            or is_template_placeholder(s)
            or is_administrative_noise(s)
            for s in sents
        ):
            should_split = True

    initial = sents if should_split else [line]
    expanded: list[str] = []
    for seg in initial:
        # Also split dual-analyte semicolon clauses ("HbA1c measured 5.9%; eAG was 123 mg/dL")
        # when semicolon is followed by an independent measurement rather than a trailing range/flag attribute.
        if ";" in seg and not is_instruction_or_protocol_boilerplate(seg):
            semi_parts = [p.strip() for p in seg.split(";") if p.strip()]
            if len(semi_parts) >= 2:
                current_chunk = semi_parts[0]
                for nxt in semi_parts[1:]:
                    if (
                        _SEMI_REF_ATTR_RE.match(nxt)
                        or _SEMI_FLAG_ATTR_RE.match(nxt)
                        or is_flag_token(nxt)
                        or "do not interpret" in nxt.lower()
                    ):
                        current_chunk = f"{current_chunk}; {nxt}"
                    elif (
                        _SENTENCE_MEASUREMENT_RE.match(strip_list_prefix(nxt))
                        or (
                            _SINGLE_LINE_KV_RE.match(strip_list_prefix(nxt))
                            and not is_instruction_or_protocol_boilerplate(nxt)
                        )
                    ):
                        expanded.append(current_chunk)
                        current_chunk = nxt
                    else:
                        current_chunk = f"{current_chunk}; {nxt}"
                expanded.append(current_chunk)
                continue
        expanded.append(seg)
    return expanded


def _extract_semicolon_subfields(text: str) -> tuple[str, str | None, str | None]:
    """Peel trailing '; Reference range: ...' and '; Flag: ...' clauses off a single parameter expression."""
    if ";" not in text:
        return text, None, None
    parts = [p.strip() for p in text.split(";") if p.strip()]
    if len(parts) <= 1:
        return text, None, None
    kept: list[str] = [parts[0]]
    semi_range: str | None = None
    semi_flag: str | None = None
    for part in parts[1:]:
        ref_m = _SEMI_REF_ATTR_RE.match(part)
        if ref_m and semi_range is None:
            cand_r = normalize_optional_value(ref_m.group("val"))
            if cand_r and is_plausible_range(cand_r):
                semi_range = cand_r
                continue
        flag_m = _SEMI_FLAG_ATTR_RE.match(part)
        if flag_m and semi_flag is None:
            cand_f = normalize_optional_value(flag_m.group("val"))
            if cand_f:
                semi_flag = cand_f
                continue
        if semi_flag is None and is_flag_token(part):
            semi_flag = normalize_optional_value(part.rstrip(".;").strip())
            continue
        kept.append(part)
    return "; ".join(kept), semi_range, semi_flag


def _attach_trailing_range_to_candidates(
    candidates: list[CandidateRecord],
    para_idx: int,
    ref_range: str,
    for_param: str | None,
    raw_line: str,
) -> bool:
    """Attach a follow-up reference interval sentence onto the matching candidate in the current paragraph."""
    if not candidates or not is_plausible_range(ref_range):
        return False
    para_cands = [
        c
        for c in candidates
        if c.source_location and c.source_location.paragraph_index == para_idx
    ]
    if not para_cands:
        return False
    target: CandidateRecord | None = None
    if for_param:
        needle = re.sub(r"[^a-z0-9]", "", for_param.lower())
        for cand in reversed(para_cands):
            p_low = re.sub(r"[^a-z0-9]", "", cand.parameter.lower())
            np_low = re.sub(r"[^a-z0-9]", "", (cand.normalized_parameter or "").lower())
            if needle and (needle in p_low or needle in np_low):
                target = cand
                break
    if target is None and for_param is None:
        if para_cands[-1].reference_range is None:
            target = para_cands[-1]
    if target is not None and target.reference_range is None:
        target.reference_range = ref_range
        target.field_confidence.reference_range = "medium"
        target.raw_text = f"{target.raw_text} | {raw_line}"
        return True
    return False


def _try_extract_comma_summary_parameters(
    line: str,
    para_item: ExtractedParagraphItem,
    section_context: str | None = None,
) -> list[CandidateRecord]:
    """Extract comma-separated inline summary values (e.g. 'Neutrophils 78%, lymphocytes 15%, ...')."""
    if "," not in line:
        return []
    body = re.sub(
        r"^[A-Za-z][A-Za-z0-9\s/()\-]{1,40}:\s*",
        "",
        strip_list_prefix(line),
    ).strip().rstrip(".")
    segments = [seg.strip() for seg in body.split(",") if seg.strip()]
    if len(segments) < 2:
        return []
    extracted: list[CandidateRecord] = []
    resolved_src: ParameterSourceType = "textbox" if para_item.is_textbox else "sentence"
    item_re = re.compile(
        rf"^(?P<param>[A-Za-z][A-Za-z0-9\s()/%+\-&]{{1,35}}?)\s+(?P<val_unit>{_COMP_OP}?\s*[-+]?{_NUMBER_CORE}\s*{UNIT_PATTERN})$"
    )
    for seg in segments:
        m = item_re.match(seg)
        if not m:
            continue
        pname = normalize_optional_value(m.group("param"))
        val_unit = normalize_optional_value(m.group("val_unit"))
        if not pname or not val_unit or is_metadata_label(pname) or pname.lower() in _NON_PARAM_NAMES:
            continue
        val, unit = split_value_and_unit(val_unit)
        if val is None:
            continue
        extracted.append(
            CandidateRecord(
                parameter=pname,
                normalized_parameter=normalize_parameter_name(pname),
                value=val,
                unit=unit,
                reference_range=None,
                result_flag=None,
                section_context=section_context,
                source_type=resolved_src,
                source_location=para_location(para_item, resolved_src),
                raw_text=line,
                confidence="medium",
                field_confidence=FieldConfidence(
                    parameter="medium",
                    value="medium",
                    unit="medium" if unit else None,
                ),
            )
        )
    return extracted if len(extracted) >= 2 else []


@dataclass(slots=True)
class ParagraphContextState:
    active_section: str | None = None
    in_susceptibility_section: bool = False


def para_location(
    para_item: ExtractedParagraphItem, source_type: ParameterSourceType
) -> SourceLocation:
    prefix = "Text Box, " if para_item.is_textbox else ""
    return SourceLocation(
        source_type=source_type,
        section_index=para_item.section_index,
        paragraph_index=para_item.paragraph_index,
        location_label=f"{prefix}Section {para_item.section_index + 1}, Paragraph {para_item.paragraph_index + 1}",
    )


def _is_heading_style(style_name: str | None) -> bool:
    if not style_name:
        return False
    low = style_name.lower()
    return low.startswith(("heading", "title", "subtitle"))


def _parse_single_line_parameter(
    line: str,
    para_item: ExtractedParagraphItem,
    source_type: ParameterSourceType | None = None,
    section_context: str | None = None,
) -> CandidateRecord | None:
    stripped_line = strip_list_prefix(line)
    match = _SINGLE_LINE_KV_RE.match(stripped_line)
    if not match:
        return None

    param_name = normalize_optional_value(match.group("param"))
    if (
        not param_name
        or param_name.lower() in _NON_PARAM_NAMES
        or not re.search(r"[A-Za-z]", param_name)
        or is_metadata_label(param_name)
        or is_section_heading(param_name)
    ):
        return None

    if len(param_name.split()) > 6:
        return None

    resolved_source: ParameterSourceType = (
        "textbox" if para_item.is_textbox else (source_type or "paragraph")
    )

    raw_rest, semi_range, semi_flag = _extract_semicolon_subfields(match.group("rest").strip())
    rest = re.sub(r"^(?:result|observed\s*value|reported\s*value|value)\s*:\s*", "", raw_rest, flags=re.IGNORECASE).strip()
    rem_raw, ref_range, result_flag, _, _ = extract_inline_range_and_flag(
        rest, existing_range=semi_range, existing_flag=semi_flag
    )
    rem_val = normalize_optional_value(rem_raw.rstrip(".;").strip() if rem_raw else rem_raw)

    # Check explicit missing/pending/not-provided/unavailable/placeholder marker on remaining token
    missing_reason = classify_missing_token(rem_raw)
    if rem_val is None and missing_reason in {
        "pending",
        "not_provided",
        "unavailable",
        "placeholder",
        "not_applicable",
        "blank",
    }:
        # Only retain bare "-"/"(blank)" as parameter if an explicit ref_range or explicit status token accompanied it
        if missing_reason == "blank" and ref_range is None and (rem_raw or "").lower().strip() not in {"(blank)", "blank", "-"}:
            return None
        return CandidateRecord(
            parameter=param_name,
            normalized_parameter=normalize_parameter_name(param_name),
            value=None,
            unit=None,
            reference_range=ref_range,
            result_flag=result_flag,
            section_context=section_context,
            missing_reason=missing_reason,
            source_type=resolved_source,
            source_location=para_location(para_item, resolved_source),
            raw_text=line,
            field_confidence=FieldConfidence(
                parameter="high",
                value=None,
                unit=None,
                reference_range="medium" if ref_range else None,
                result_flag="medium" if result_flag else None,
            ),
        )

    val_candidate = rem_val
    if val_candidate is not None and result_flag is None:
        stripped_val, inline_flag = extract_inline_flag(val_candidate)
        if inline_flag is not None:
            val_candidate = stripped_val
            result_flag = inline_flag

    if not is_plausible_result_value(val_candidate):
        return None
    if val_candidate and looks_like_date_or_id_value(val_candidate):
        return None

    value, unit = split_value_and_unit(val_candidate)
    return CandidateRecord(
        parameter=param_name,
        normalized_parameter=normalize_parameter_name(param_name),
        value=value,
        unit=unit,
        reference_range=ref_range,
        result_flag=result_flag,
        section_context=section_context,
        source_type=resolved_source,
        source_location=para_location(para_item, resolved_source),
        raw_text=line,
        field_confidence=FieldConfidence(
            parameter="high",
            value="high" if value else None,
            unit="medium" if unit else None,
            reference_range="medium" if ref_range else None,
            result_flag="medium" if result_flag else None,
        ),
    )


def _parse_sentence_parameter(
    line: str,
    para_item: ExtractedParagraphItem,
    section_context: str | None = None,
) -> CandidateRecord | None:
    stripped_line = strip_list_prefix(line)
    main_line, semi_range, semi_flag = _extract_semicolon_subfields(stripped_line)
    match = _SENTENCE_MEASUREMENT_RE.match(main_line)
    if not match:
        return None

    raw_param = normalize_optional_value(match.group("param"))
    param_name = (
        re.sub(
            r"^(?:the\s+(?:calculated|measured|observed|reported)\s+|the\s+)",
            "",
            raw_param,
            flags=re.IGNORECASE,
        ).strip()
        if raw_param
        else None
    )
    if (
        not param_name
        or param_name.lower() in _NON_PARAM_NAMES
        or not re.search(r"[A-Za-z]", param_name)
        or is_metadata_label(param_name)
        or is_section_heading(param_name)
    ):
        return None
    if len(param_name.split()) > 7:
        return None

    raw_val_unit = normalize_optional_value(match.group("val_unit"))
    val_unit = raw_val_unit.rstrip(".;").strip() if raw_val_unit else None
    if not val_unit or not is_plausible_result_value(val_unit):
        return None

    value, unit = split_value_and_unit(val_unit)
    raw_range = match.group("range") or semi_range
    ref_range = normalize_optional_value(raw_range.rstrip(".").strip() if raw_range else raw_range)
    if ref_range and not is_plausible_range(ref_range):
        ref_range = None

    resolved_source: ParameterSourceType = "textbox" if para_item.is_textbox else "sentence"
    return CandidateRecord(
        parameter=param_name,
        normalized_parameter=normalize_parameter_name(param_name),
        value=value,
        unit=unit,
        reference_range=ref_range,
        result_flag=semi_flag,
        section_context=section_context,
        source_type=resolved_source,
        source_location=para_location(para_item, resolved_source),
        raw_text=line,
        confidence="medium",
        field_confidence=FieldConfidence(
            parameter="medium",
            value="medium" if value else None,
            unit="medium" if unit else None,
            reference_range="medium" if ref_range else None,
            result_flag="medium" if semi_flag else None,
        ),
    )


def _looks_like_wrapped_name_prefix(line: str) -> bool:
    """Return True if a short standalone line looks like part of a wrapped parameter name."""
    if not line or ":" in line or is_section_heading(line) or is_metadata_label(line):
        return False
    lower = line.lower()
    if any(
        word in lower
        for word in (
            "panel",
            "report",
            "profile",
            "section",
            "department",
            "notes",
            "summary",
            "findings",
            "results",
            "comment",
        )
    ):
        return False
    return len(line.split()) <= 4 and not re.search(r"\d", line) and not is_plausible_result_value(line)


def _looks_like_stacked_param_header(line: str) -> bool:
    """Return True when a standalone line is a plausible parameter heading for unlabeled stacked blocks."""
    if not line or ":" in line:
        return False
    if (
        is_section_heading(line)
        or is_likely_allcaps_banner(line)
        or is_metadata_label(line)
        or is_administrative_noise(line)
        or is_plausible_result_value(line)
        or looks_like_unit_token(line)
        or is_plausible_range(line)
        or is_flag_token(line)
    ):
        return False
    return bool(re.search(r"[A-Za-z]", line)) and len(line.split()) <= 6


def _split_pseudo_table_cells(orig_line: str) -> list[str] | None:
    """Split tab-separated or wide-column pseudo-table paragraph lines into cell tokens if tabular."""
    if "\t" not in orig_line and "   " not in orig_line:
        return None
    parts = [normalize_inline_text(p) for p in re.split(r"\t+|\s{3,}", orig_line)]
    cells = [p for p in parts if p]
    if len(cells) < 2 or len(cells) > 7:
        return None
    if cells[0].rstrip().endswith(":") or (len(cells) == 2 and ":" in cells[0]):
        return None
    return cells


def _try_extract_narrative_field(
    line: str,
    orig_line: str,
    para_item: ExtractedParagraphItem,
    active_section: str | None,
    in_narrative_section: bool,
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
) -> NarrativeFinding | None:
    """Extract clinical/microbiology/pathology narrative fields across departments without swallowing lab parameters."""
    m = re.match(r"^\s*([A-Za-z][A-Za-z0-9\s/()\-]{1,45}?)\s*:\s*(.*)$", line)
    if not m:
        return None
    label = normalize_inline_text(m.group(1))
    val_raw = normalize_inline_text(m.group(2))
    label_low = label.lower()

    if is_administrative_noise(line) or is_administrative_noise(label):
        return None

    is_micro_label = label_low in MICROBIOLOGY_NARRATIVE_LABELS or (
        is_microbiology_section(active_section)
        and any(tok in label_low for tok in ("culture", "organism", "colony", "stain", "incubation"))
    )
    is_clinical_label = label_low in CLINICAL_NARRATIVE_LABELS
    meta_key = classify_metadata_key(label)

    # Keep non-narrative administrative metadata (e.g. Report ID, Method, Disclaimer) in metadata, not narrative_findings
    if meta_key and not is_micro_label and not (
        in_narrative_section and meta_key in {"collection_date", "report_date", "specimen"}
    ):
        return None

    # Outside narrative/microbiology sections, extract labeled fields ONLY if they are known clinical narrative labels
    # with descriptive non-numeric text (or blank/placeholder)
    if not (is_micro_label or is_clinical_label or (in_narrative_section and (not val_raw or is_template_placeholder(val_raw) or meta_key in {"collection_date", "report_date", "specimen"}))):
        return None

    if val_raw and not is_template_placeholder(val_raw) and not is_micro_label and is_plausible_result_value(val_raw):
        return None

    if meta_key and val_raw and not is_template_placeholder(val_raw) and classify_missing_token(val_raw) is None:
        metadata_fields.setdefault(meta_key, val_raw)
        raw_metadata_entries.append(f"{label}: {val_raw}")

    status: NarrativeFindingStatus
    text_val: str | None
    evidence_note: str | None = None
    if is_template_placeholder(val_raw):
        status = "template_placeholder"
        text_val = val_raw
    elif not val_raw or classify_missing_token(val_raw) is not None:
        status = "missing_value"
        text_val = None
    elif is_instruction_or_protocol_boilerplate(val_raw):
        status = "uncertain_boilerplate"
        text_val = val_raw
        evidence_note = "Procedural instruction or protocol boilerplate; not classified as a confirmed patient finding."
    else:
        status = "reported"
        text_val = val_raw.rstrip(".").strip() or val_raw

    src_type: ParameterSourceType = "textbox" if para_item.is_textbox else "paragraph"
    return NarrativeFinding(
        label=label,
        text=text_val,
        section=active_section,
        status=status,
        evidence_note=evidence_note,
        source_location=para_location(para_item, src_type),
        raw_text=orig_line,
    )


def extract_from_paragraph_stream(
    paragraphs: list[ExtractedParagraphItem],
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
    global_warnings: list[str],
    narrative_findings_out: list[NarrativeFinding],
    antibiotic_panels_out: list[AntibioticSensitivityPanel],
    context_state: ParagraphContextState,
) -> tuple[list[CandidateRecord], bool]:
    """
    Extract candidates & narrative findings from a contiguous run of paragraphs sharing `context_state`.

    Returns `(candidates, saw_substantive_content)` so table continuation logic knows whether a section or
    unrelated content separated two tables.
    """
    candidates: list[CandidateRecord] = []
    logical_lines: list[tuple[str, str, ExtractedParagraphItem]] = []
    for para in paragraphs:
        sub_lines = normalize_multiline_block(para.raw_text)
        for sub in sub_lines:
            clauses = _split_top_level_clauses(sub.normalized)
            if len(clauses) > 1:
                for cl in clauses:
                    logical_lines.append((cl, cl, para))
            else:
                logical_lines.append((sub.original, sub.normalized, para))

    idx = 0
    n = len(logical_lines)
    saw_substantive_break = False

    while idx < n:
        orig_line, raw_line, para_item = logical_lines[idx]
        line = strip_list_prefix(raw_line)
        active_section = context_state.active_section
        in_narrative_section = is_narrative_section(active_section) or context_state.in_susceptibility_section

        # Section / study headings
        is_heading_para = _is_heading_style(para_item.style_name) and len(line.split()) <= 8 and ":" not in line
        if ((is_section_heading(line) or is_likely_allcaps_banner(line) or is_heading_para) and ":" not in line):
            if is_microbiology_section(active_section) and is_microbiology_section(line) and line.lower() != (active_section or "").lower():
                src_type_h: ParameterSourceType = "textbox" if para_item.is_textbox else "paragraph"
                narrative_findings_out.append(
                    NarrativeFinding(
                        label="Section / Study Heading",
                        text=line,
                        section=active_section,
                        status="template_heading",
                        evidence_note="Fixed section or study heading printed in the report.",
                        source_location=para_location(para_item, src_type_h),
                        raw_text=orig_line,
                    )
                )
            context_state.active_section = line
            context_state.in_susceptibility_section = False
            saw_substantive_break = True
            idx += 1
            continue

        # 0. Pseudo-tables inside paragraphs (tabs or 3+ spaces)
        pseudo_first = _split_pseudo_table_cells(orig_line)
        if pseudo_first is not None:
            block_rows: list[list[str]] = [pseudo_first]
            j = idx + 1
            while j < n:
                nxt_orig, _, _ = logical_lines[j]
                nxt_cells = _split_pseudo_table_cells(nxt_orig)
                if nxt_cells is None:
                    break
                block_rows.append(nxt_cells)
                j += 1
            if len(block_rows) >= 2 or len(pseudo_first) >= 3:
                max_c = max(len(r) for r in block_rows)
                padded_text = [r + [""] * (max_c - len(r)) for r in block_rows]
                cell_stubs = [[None] * max_c for _ in block_rows]
                pseudo_src: ParameterSourceType = "textbox" if para_item.is_textbox else "paragraph"
                table_cands, _ = extract_single_table_grid(
                    text_grid=padded_text,
                    raw_grid=padded_text,
                    cell_grid=cell_stubs,
                    table_index=para_item.paragraph_index,
                    source_type=pseudo_src,
                    is_textbox=para_item.is_textbox,
                    is_nested=False,
                    metadata_fields=metadata_fields,
                    raw_metadata_entries=raw_metadata_entries,
                    global_warnings=global_warnings,
                    antibiotic_panels_out=antibiotic_panels_out,
                    narrative_findings_out=narrative_findings_out,
                    active_section=active_section,
                    para_provenance=para_item,
                )
                candidates.extend(table_cands)
                saw_substantive_break = True
                idx = j
                continue

        # 0a. Wide-spaced / tabbed multi-label metadata form rows (e.g. "Specimen:      Collected:      Received:")
        if ("\t" in orig_line or re.search(r"\s{3,}", orig_line)) and extract_metadata_from_text(
            orig_line, metadata_fields, raw_metadata_entries
        ):
            idx += 1
            continue

        # 0b. Clinical / microbiology narrative KV fields
        narrative_item = _try_extract_narrative_field(
            line=line,
            orig_line=orig_line,
            para_item=para_item,
            active_section=active_section,
            in_narrative_section=in_narrative_section,
            metadata_fields=metadata_fields,
            raw_metadata_entries=raw_metadata_entries,
        )
        if narrative_item is not None:
            narrative_findings_out.append(narrative_item)
            saw_substantive_break = True
            idx += 1
            continue

        # 1. Metadata & administrative disclaimers
        if extract_metadata_from_text(line, metadata_fields, raw_metadata_entries):
            idx += 1
            continue
        if is_administrative_noise(line):
            idx += 1
            continue

        # 1a-0. Follow-up standalone reference interval or Flag sentences within the same paragraph
        sep_range_m = _SEPARATE_RANGE_SENTENCE_RE.match(line)
        if sep_range_m:
            cand_r = normalize_optional_value(sep_range_m.group("range"))
            cand_r = cand_r.rstrip(".").strip() if cand_r else cand_r
            for_param = normalize_optional_value(sep_range_m.groupdict().get("for_param"))
            if cand_r and _attach_trailing_range_to_candidates(
                candidates, para_item.paragraph_index, cand_r, for_param, line
            ):
                saw_substantive_break = True
                idx += 1
                continue

        flag_line_m = _STANDALONE_FLAG_LINE_RE.match(line)
        if flag_line_m and candidates:
            last_cand = candidates[-1]
            if (
                last_cand.source_location
                and last_cand.source_location.paragraph_index == para_item.paragraph_index
                and last_cand.result_flag is None
            ):
                cand_f = normalize_optional_value(flag_line_m.group("flag"))
                cand_f = cand_f.rstrip(".").strip() if cand_f else cand_f
                if cand_f:
                    last_cand.result_flag = cand_f
                    last_cand.field_confidence.result_flag = "high"
                    last_cand.raw_text = f"{last_cand.raw_text} | {line}"
                    saw_substantive_break = True
                    idx += 1
                    continue

        # 1a-1. Protocol instructions, legends, and boilerplate never enter parameter extraction
        if is_instruction_or_protocol_boilerplate(line):
            lower_bp = line.lower()
            is_meta_absence_note = any(
                p in lower_bp
                for p in (
                    "no reference interval is printed",
                    "does not include a flag",
                    "does not state a result flag",
                    "intentionally repeats table values",
                )
            )
            if not is_meta_absence_note:
                src_type_bp: ParameterSourceType = "textbox" if para_item.is_textbox else "paragraph"
                narrative_findings_out.append(
                    NarrativeFinding(
                        label="Instruction / Protocol Text",
                        text=line,
                        section=active_section,
                        status="uncertain_boilerplate",
                        evidence_note="Procedural instruction or protocol boilerplate; not classified as a confirmed patient finding.",
                        source_location=para_location(para_item, src_type_bp),
                        raw_text=orig_line,
                    )
                )
            saw_substantive_break = True
            idx += 1
            continue

        # 1a-2. Comma-delimited analyte summary lists (e.g. "Differential count note: Neutrophils 78%, ...")
        comma_summary = _try_extract_comma_summary_parameters(
            line, para_item, section_context=active_section
        )
        if comma_summary:
            candidates.extend(comma_summary)
            saw_substantive_break = True
            idx += 1
            continue

        # 1a. Semicolon-delimited multiple parameters (without mis-splitting trailing Ref/Flag subfields)
        if ";" in line and line.count(":") >= 2:
            segments = [seg.strip() for seg in line.split(";") if seg.strip()]
            has_attr_only = any(_SEMI_REF_ATTR_RE.match(s) or _SEMI_FLAG_ATTR_RE.match(s) for s in segments[1:])
            if not has_attr_only:
                parsed_multi: list[CandidateRecord] = []
                for seg in segments:
                    if extract_metadata_from_text(seg, metadata_fields, raw_metadata_entries):
                        continue
                    seg_cand = _parse_single_line_parameter(
                        seg, para_item, section_context=active_section
                    )
                    if seg_cand is not None:
                        parsed_multi.append(seg_cand)
                if len(parsed_multi) >= 2:
                    candidates.extend(parsed_multi)
                    saw_substantive_break = True
                    idx += 1
                    continue

        # 1b. Merge wrapped multi-line parameter name before ":" or before subline fields
        if idx + 1 < n and _looks_like_wrapped_name_prefix(line):
            _, next_raw_line, next_para = logical_lines[idx + 1]
            next_line = strip_list_prefix(next_raw_line)
            is_continuation_hint = (
                next_para.paragraph_index == para_item.paragraph_index
                or line.endswith(("-", "/", "("))
                or next_line.startswith("(")
            )
            if (
                is_continuation_hint
                and not _SUBLINE_FIELD_RE.match(next_line)
                and not extract_metadata_from_text(next_line, {}, [])
            ):
                if _SINGLE_LINE_KV_RE.match(next_line) or (
                    idx + 2 < n
                    and _looks_like_wrapped_name_prefix(next_line)
                    and _SUBLINE_FIELD_RE.match(logical_lines[idx + 2][1])
                ):
                    merged_line = f"{line} {next_line}"
                    logical_lines[idx + 1] = (merged_line, merged_line, para_item)
                    idx += 1
                    continue

        # 2. Explicit multi-line sub-labeled record (Result:/Unit:/Range:/Flag:)
        if (
            _looks_like_stacked_param_header(line)
            and idx + 1 < n
            and _SUBLINE_FIELD_RE.match(logical_lines[idx + 1][1])
        ):
            block_lines = [line]
            val: str | None = None
            unit: str | None = None
            ref_range: str | None = None
            result_flag: str | None = None
            missing_reason: str | None = None
            j = idx + 1
            while j < n:
                _, sub_line, _ = logical_lines[j]
                sub_m = _SUBLINE_FIELD_RE.match(sub_line)
                if not sub_m:
                    break
                block_lines.append(sub_line)
                lbl = sub_m.group("label").lower()
                raw_sub_val = sub_m.group("val")
                lbl_val = normalize_optional_value(raw_sub_val)
                if "flag" in lbl or "status" in lbl or "remark" in lbl:
                    result_flag = lbl_val
                elif "unit" in lbl:
                    unit = lbl_val
                elif "ref" in lbl or "normal" in lbl:
                    ref_range = lbl_val
                else:
                    val = lbl_val
                    missing_reason = classify_missing_token(raw_sub_val) if val is None else None
                j += 1

            if unit is None and val is not None:
                val, split_u = split_value_and_unit(val)
                if split_u:
                    unit = split_u

            resolved_source: ParameterSourceType = (
                "textbox" if para_item.is_textbox else "multiline_paragraph"
            )
            candidates.append(
                CandidateRecord(
                    parameter=line,
                    normalized_parameter=normalize_parameter_name(line),
                    value=val,
                    unit=unit,
                    reference_range=ref_range,
                    result_flag=result_flag,
                    section_context=active_section,
                    missing_reason=missing_reason,
                    source_type=resolved_source,
                    source_location=para_location(para_item, resolved_source),
                    raw_text=" | ".join(block_lines),
                    field_confidence=FieldConfidence(
                        parameter="high",
                        value="high" if val else None,
                        unit="high" if unit else None,
                        reference_range="high" if ref_range else None,
                        result_flag="high" if result_flag else None,
                    ),
                )
            )
            saw_substantive_break = True
            idx = j
            continue

        # 2b. Stacked UNLABELED multi-line record ("Hemoglobin\n13.5\ng/dL\n12.0 - 16.0")
        if _looks_like_stacked_param_header(line) and idx + 1 < n:
            _, line1_norm, _ = logical_lines[idx + 1]
            l1 = strip_list_prefix(line1_norm)
            rem1, r1, f1, _, _ = extract_inline_range_and_flag(l1)
            m1_reason = classify_missing_token(l1 if rem1 is None else rem1)
            is_val_line = (
                (
                    rem1 is not None
                    and is_plausible_result_value(rem1)
                    and not (is_strict_interval_range(rem1) and "/" not in rem1)
                    and not looks_like_date_or_id_value(rem1)
                )
                or (rem1 is None and m1_reason in {"pending", "not_provided", "unavailable", "placeholder"})
            )
            if is_val_line:
                val_2b, unit_2b = split_value_and_unit(rem1) if rem1 is not None else (None, None)
                range_2b = r1
                flag_2b = f1
                block_lines_2b = [line, l1]
                j = idx + 2
                while j < n and j < idx + 5:
                    _, sub_l, _ = logical_lines[j]
                    sub_l = strip_list_prefix(sub_l)
                    if ":" in sub_l and not _SUBLINE_FIELD_RE.match(sub_l):
                        break
                    sub_m = _SUBLINE_FIELD_RE.match(sub_l)
                    if sub_m:
                        lbl = sub_m.group("label").lower()
                        lbl_val = normalize_optional_value(sub_m.group("val"))
                        if "unit" in lbl and unit_2b is None:
                            unit_2b = lbl_val
                            block_lines_2b.append(sub_l)
                            j += 1
                            continue
                        if ("ref" in lbl or "normal" in lbl) and range_2b is None:
                            range_2b = lbl_val
                            block_lines_2b.append(sub_l)
                            j += 1
                            continue
                        if ("flag" in lbl or "status" in lbl) and flag_2b is None:
                            flag_2b = lbl_val
                            block_lines_2b.append(sub_l)
                            j += 1
                            continue
                        break
                    if unit_2b is None and looks_like_unit_token(sub_l):
                        unit_2b = normalize_optional_value(sub_l)
                        block_lines_2b.append(sub_l)
                        j += 1
                        continue
                    if range_2b is None:
                        paren_only = re.match(r"^\(\s*([^)]+)\s*\)$", sub_l)
                        cand_r = normalize_optional_value(paren_only.group(1) if paren_only else sub_l)
                        if cand_r and is_strict_interval_range(cand_r):
                            range_2b = cand_r
                            block_lines_2b.append(sub_l)
                            j += 1
                            continue
                    if flag_2b is None and is_flag_token(sub_l):
                        flag_2b = normalize_optional_value(sub_l)
                        block_lines_2b.append(sub_l)
                        j += 1
                        continue
                    break

                resolved_source_2b: ParameterSourceType = (
                    "textbox" if para_item.is_textbox else "multiline_paragraph"
                )
                candidates.append(
                    CandidateRecord(
                        parameter=line,
                        normalized_parameter=normalize_parameter_name(line),
                        value=val_2b,
                        unit=unit_2b,
                        reference_range=range_2b,
                        result_flag=flag_2b,
                        section_context=active_section,
                        missing_reason=m1_reason if val_2b is None else None,
                        source_type=resolved_source_2b,
                        source_location=para_location(para_item, resolved_source_2b),
                        raw_text=" | ".join(block_lines_2b),
                        confidence="medium",
                        field_confidence=FieldConfidence(
                            parameter="medium",
                            value="medium" if val_2b else None,
                            unit="medium" if unit_2b else None,
                            reference_range="medium" if range_2b else None,
                            result_flag="medium" if flag_2b else None,
                        ),
                    )
                )
                saw_substantive_break = True
                idx = j
                continue

        # 3. Single-line KV parameter + trailing sublines
        single = _parse_single_line_parameter(
            line, para_item, section_context=active_section
        )
        if single is not None:
            j = idx + 1
            consumed_subline = False
            while j < n:
                _, next_line, _ = logical_lines[j]
                sub_m = _SUBLINE_FIELD_RE.match(next_line)
                if sub_m:
                    lbl = sub_m.group("label").lower()
                    lbl_val = normalize_optional_value(sub_m.group("val"))
                    consumed_subline = True
                    if ("flag" in lbl or "status" in lbl or "remark" in lbl) and single.result_flag is None:
                        clean_flag = lbl_val.rstrip(".").strip() if lbl_val else lbl_val
                        single.result_flag = clean_flag
                        single.field_confidence.result_flag = "high" if clean_flag else None
                    elif "unit" in lbl and single.unit is None:
                        single.unit = lbl_val
                        single.field_confidence.unit = "high" if lbl_val else None
                    elif ("ref" in lbl or "normal" in lbl) and single.reference_range is None:
                        clean_ref = lbl_val.rstrip(".").strip() if lbl_val else lbl_val
                        single.reference_range = clean_ref
                        single.field_confidence.reference_range = "high" if clean_ref else None
                    elif "val" in lbl or "result" in lbl:
                        break
                    single.raw_text = f"{single.raw_text} | {next_line}"
                    j += 1
                    continue
                if single.unit is None and looks_like_unit_token(next_line):
                    single.unit = normalize_optional_value(next_line)
                    single.field_confidence.unit = "medium" if single.unit else None
                    single.raw_text = f"{single.raw_text} | {next_line}"
                    consumed_subline = True
                    j += 1
                    continue
                if single.reference_range is None:
                    paren_only = re.match(r"^\(\s*([^)]+)\s*\)$", next_line)
                    if paren_only and is_plausible_range(paren_only.group(1)):
                        single.reference_range = normalize_optional_value(paren_only.group(1))
                        single.field_confidence.reference_range = "medium" if single.reference_range else None
                        single.raw_text = f"{single.raw_text} | {next_line}"
                        consumed_subline = True
                        j += 1
                        continue
                break
            if consumed_subline and not para_item.is_textbox:
                single.source_type = "multiline_paragraph"
                single.source_location.source_type = "multiline_paragraph"
            candidates.append(single)
            saw_substantive_break = True
            idx = j
            continue

        # 4. Sentence-based parameter expression
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", line) if s.strip()]
        s_idx = 0
        matched_any_param = False
        while s_idx < len(sentences):
            sent = sentences[s_idx]
            sentence_rec = _parse_sentence_parameter(
                sent, para_item, section_context=active_section
            )
            if sentence_rec is not None:
                matched_any_param = True
                saw_substantive_break = True
                if sentence_rec.reference_range is None and s_idx + 1 < len(sentences):
                    nxt_sent = sentences[s_idx + 1]
                    range_sent_m = _SEPARATE_RANGE_SENTENCE_RE.match(nxt_sent)
                    if range_sent_m:
                        for_p = normalize_optional_value(range_sent_m.groupdict().get("for_param"))
                        matches_param = (
                            for_p is None
                            or re.sub(r"[^a-z0-9]", "", for_p.lower())
                            in re.sub(r"[^a-z0-9]", "", sentence_rec.parameter.lower())
                        )
                        cand_r = normalize_optional_value(range_sent_m.group("range"))
                        cand_r = cand_r.rstrip(".").strip() if cand_r else cand_r
                        if matches_param and cand_r and is_plausible_range(cand_r):
                            sentence_rec.reference_range = cand_r
                            sentence_rec.field_confidence.reference_range = "medium"
                            sentence_rec.raw_text = f"{sentence_rec.raw_text} {nxt_sent}"
                            s_idx += 1
                candidates.append(sentence_rec)
            s_idx += 1

        # 5. Preserve remaining clinical narrative findings or template instructions inside sections
        if (
            not matched_any_param
            and line
            and (
                in_narrative_section
                or is_instruction_or_protocol_boilerplate(line)
                or (len(line.split()) >= 5 and bool(re.search(r"[.!?]$", line)))
            )
        ):
            src_type_n: ParameterSourceType = "textbox" if para_item.is_textbox else "paragraph"
            if is_instruction_or_protocol_boilerplate(line):
                nf_label = "Instruction / Protocol Text"
                nf_status: NarrativeFindingStatus = "uncertain_boilerplate"
                nf_note: str | None = (
                    "Procedural instruction or protocol boilerplate; not classified as a confirmed patient finding."
                )
            else:
                nf_label = "Clinical Finding"
                nf_status = "reported"
                nf_note = None
            narrative_findings_out.append(
                NarrativeFinding(
                    label=nf_label,
                    text=line,
                    section=active_section,
                    status=nf_status,
                    evidence_note=nf_note,
                    source_location=para_location(para_item, src_type_n),
                    raw_text=orig_line,
                )
            )
            saw_substantive_break = True
        elif not matched_any_param and line:
            saw_substantive_break = True

        idx += 1

    return candidates, saw_substantive_break
