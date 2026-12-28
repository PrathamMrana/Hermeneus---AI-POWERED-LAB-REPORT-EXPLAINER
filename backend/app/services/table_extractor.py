"""Generalized table structure analyzer and extractor for lab, susceptibility, metadata, legend, and narrative tables."""

import re
from app.schemas.report import (
    AntibioticSensitivityEntry,
    AntibioticSensitivityPanel,
    ExtractionConfidence,
    ExtractionStatus,
    FieldConfidence,
    NarrativeFinding,
    NarrativeFindingStatus,
    ParameterSourceType,
    SourceLocation,
)
from app.services.clinical_value_parser import (
    FLAG_TOKENS,
    extract_inline_range_and_flag,
    is_flag_token,
    is_plausible_range,
    is_plausible_result_value,
    is_qualitative_result,
    is_strict_interval_range,
    looks_like_unit_token,
    parse_multiline_cell_details,
    split_value_and_unit,
)
from app.services.extraction_models import CandidateRecord
from app.services.metadata_classifier import (
    classify_metadata_key,
    is_administrative_noise,
    is_instruction_or_protocol_boilerplate,
    is_likely_allcaps_banner,
    is_metadata_label,
    is_section_heading,
    is_template_placeholder,
    looks_like_date_or_id_value,
    normalize_parameter_name,
)
from app.services.text_normalizer import (
    classify_missing_token,
    is_repeated_header_row,
    match_header_role,
    normalize_header_token,
    normalize_inline_text,
    normalize_optional_value,
)

_LEGEND_HEADER_KEYWORDS = {
    "category",
    "classification",
    "risk category",
    "risk level",
    "risk",
    "grade",
    "stage",
    "criteria",
    "cutoff",
    "threshold",
    "level",
    "definition",
}

_NARRATIVE_TABLE_HEADERS = {
    "description",
    "section",
    "findings",
    "finding",
    "impression",
    "interpretation",
    "comment",
    "comments",
    "notes",
    "note",
    "clinical history",
    "microscopy",
    "gross",
    "field",
    "item",
    "attribute",
    "recorded content",
    "details",
    "extraction expectation",
}


def build_aligned_table_grid(
    rows: list,
) -> tuple[list[list[str]], list[list[str]], list[list]]:
    """Expand sparse cell rows into 2D aligned text, raw-multiline, and cell-object grids."""
    max_cols = 0
    for row in rows:
        for c in row:
            max_cols = max(max_cols, c.cell_index + c.col_span)
    if max_cols == 0:
        return [], [], []

    text_grid: list[list[str]] = []
    raw_grid: list[list[str]] = []
    cell_grid: list[list] = []

    for row in rows:
        t_row = [""] * max_cols
        r_row = [""] * max_cols
        c_row: list = [None] * max_cols
        for cell in row:
            start = cell.cell_index
            if start < max_cols:
                t_row[start] = normalize_inline_text(cell.raw_text)
                r_row[start] = cell.raw_text
            for offset in range(cell.col_span):
                col = start + offset
                if col < max_cols:
                    c_row[col] = cell
        text_grid.append(t_row)
        raw_grid.append(r_row)
        cell_grid.append(c_row)

    return text_grid, raw_grid, cell_grid


def extract_metadata_from_text(
    text: str, metadata_fields: dict[str, str], raw_entries: list[str]
) -> bool:
    """Try extracting metadata key:value pairs from a line; return True if handled as metadata."""
    raw_stripped = text.strip()
    if not raw_stripped:
        return False

    # Handle multi-label form rows delimited by pipes, tabs, or >=3 spaces
    # e.g. "Report ID: 102 | Date: 2026-12-01" or "Specimen:        Collected:        Received:"
    if "|" in raw_stripped:
        segments = [normalize_inline_text(seg) for seg in raw_stripped.split("|")]
    elif "\t" in raw_stripped or re.search(r"\s{3,}", raw_stripped):
        segments = [normalize_inline_text(seg) for seg in re.split(r"\t+|\s{3,}", raw_stripped)]
    else:
        segments = [normalize_inline_text(raw_stripped)]

    segments = [s for s in segments if s]
    if len(segments) > 1:
        matched_segments = 0
        for seg in segments:
            m = re.match(r"^([^:]{2,35}):\s*(.*)$", seg)
            if m and classify_metadata_key(m.group(1)):
                matched_segments += 1
        if matched_segments >= 1 and matched_segments == len(segments):
            for seg in segments:
                m = re.match(r"^([^:]{2,35}):\s*(.*)$", seg)
                if m:
                    key = classify_metadata_key(m.group(1))
                    val = normalize_inline_text(m.group(2))
                    if key and val and not classify_missing_token(val):
                        metadata_fields.setdefault(key, val)
                        raw_entries.append(seg)
            return True

    norm = normalize_inline_text(raw_stripped)
    m = re.match(r"^([^:]{2,40}):\s*(.+)$", norm)
    if m:
        label, val = m.group(1), normalize_inline_text(m.group(2))
        meta_key = classify_metadata_key(label)
        if meta_key:
            # Never absorb adjacent blank form labels (e.g. "Collected: Received:") as a field's value
            looks_like_empty_labels = bool(
                re.match(r"^(?:[A-Za-z][A-Za-z0-9\s/().\-]{1,35}:\s*)+$", val)
            )
            if val and not looks_like_empty_labels and not classify_missing_token(val):
                metadata_fields.setdefault(meta_key, val)
                raw_entries.append(norm)
            return True
    return False


def is_metadata_table(rows: list[list[str]]) -> bool:
    """Detect tables whose primary purpose is report metadata (2-col, Label|:|Value, 4-col, 6-col)."""
    if not rows:
        return False

    for candidate_hdr in rows[:6]:
        roles = {
            match_header_role(cell)
            for cell in candidate_hdr
            if match_header_role(cell)
            in {
                "parameter",
                "value",
                "unit",
                "reference_range",
                "serial_number",
                "antibiotic",
                "sensitivity",
            }
        }
        if len(roles) >= 2:
            return False

    meta_hits = 0
    total_checked = 0
    for row in rows[:8]:
        non_empty = [normalize_inline_text(c) for c in row if normalize_inline_text(c)]
        if not non_empty:
            continue
        # Skip single banner row above metadata rows (e.g. "PATIENT INFORMATION")
        if len(non_empty) == 1 and (
            is_section_heading(non_empty[0]) or is_likely_allcaps_banner(non_empty[0])
        ):
            continue
        if len(non_empty) == 1 and ":" in non_empty[0]:
            total_checked += 1
            if is_metadata_label(non_empty[0].split(":", 1)[0]):
                meta_hits += 1
            continue

        # Handle Label | : | Value triple or multi-pair rows ignoring standalone ":" spacers
        clean_tokens = [c for c in non_empty if c != ":"]
        for idx in range(0, len(clean_tokens) - 1, 2):
            total_checked += 1
            if is_metadata_label(clean_tokens[idx]):
                meta_hits += 1

    return total_checked > 0 and meta_hits >= max(1, (total_checked + 1) // 2)


def record_metadata_table(
    rows: list[list[str]],
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
) -> None:
    for row in rows:
        non_empty = [normalize_inline_text(c) for c in row if normalize_inline_text(c)]
        if not non_empty:
            continue
        if len(non_empty) == 1:
            extract_metadata_from_text(non_empty[0], metadata_fields, raw_metadata_entries)
            continue

        # Pair cells while skipping spacer ":" columns
        clean_tokens: list[str] = []
        for idx, raw_cell in enumerate(row):
            txt = normalize_inline_text(raw_cell)
            if txt == ":":
                continue
            if txt or (idx % 2 == 1 and len(clean_tokens) % 2 == 1):
                clean_tokens.append(txt)

        if len(clean_tokens) >= 2:
            for idx in range(0, len(clean_tokens) - 1, 2):
                label = clean_tokens[idx]
                val = clean_tokens[idx + 1]
                key = classify_metadata_key(label)
                if key and val and not classify_missing_token(val):
                    metadata_fields.setdefault(key, val)
                    raw_metadata_entries.append(f"{label}: {val}")


def _find_spacer_columns(text_grid: list[list[str]], start_row: int) -> set[int]:
    """Identify columns whose sole purpose is decorative punctuation (':' or '-') between label and value."""
    data_rows = text_grid[start_row:]
    if not data_rows:
        return set()
    max_cols = max((len(r) for r in data_rows), default=0)
    spacers: set[int] = set()
    for col_idx in range(max_cols):
        vals = [
            normalize_inline_text(r[col_idx])
            for r in data_rows
            if col_idx < len(r) and normalize_inline_text(r[col_idx])
        ]
        if vals and all(v in {":", "-", "|"} for v in vals):
            spacers.add(col_idx)
    return spacers


def is_serial_sequence_column(non_empty_vals: list[str]) -> bool:
    """Detect sequential integer serial number columns (e.g. '1', '2', ..., '39') so they never map as lab values."""
    if len(non_empty_vals) < 3:
        return False
    if not all(v.isdigit() for v in non_empty_vals):
        return False
    nums = [int(v) for v in non_empty_vals]
    return nums[0] >= 1 and all(
        nums[i] > nums[i - 1] and (nums[i] - nums[i - 1]) <= 3
        for i in range(1, len(nums))
    )


def _split_two_up_header_mapping(
    row: list[str],
    skip_roles: set[str],
) -> list[dict[str, int]]:
    """
    Detect repeated horizontal column groups ('two-up' tables like Parameter|Value|Parameter|Value).

    Returns a list of mappings when >=2 independent groups are cleanly formed; empty list otherwise.
    """
    groups: list[dict[str, int]] = []
    current: dict[str, int] = {}
    for c_idx, cell in enumerate(row):
        role = match_header_role(cell)
        if not role or role in skip_roles:
            continue
        if role == "parameter" and "parameter" in current and any(
            k in current for k in ("value", "unit", "reference_range")
        ):
            groups.append(current)
            current = {"parameter": c_idx}
        elif role not in current:
            current[role] = c_idx
    if current and any(k in current for k in ("value", "unit", "reference_range")) and "parameter" in current:
        groups.append(current)
    return groups if len(groups) >= 2 else []


def detect_table_header(
    text_grid: list[list[str]],
) -> tuple[int | None, int, dict[str, int] | None, list[str] | None, str, list[dict[str, int]]]:
    """
    Detect single-row, stacked 2-row, or multi-group ('two-up') headers across up to 8 top rows.

    Returns `(header_idx, data_start_row, mapping, header_texts, table_kind, multi_mappings)`.
    """
    skip_roles = {"method", "remarks"}
    for r_idx in range(min(8, len(text_grid))):
        row = text_grid[r_idx]

        # Check multi-group ("two-up") lab tables first (e.g. Parameter|Value|Unit|Ref | Parameter|Value|Unit|Ref)
        two_up = _split_two_up_header_mapping(row, skip_roles)
        if two_up:
            return r_idx, r_idx + 1, two_up[0], row, "laboratory_parameters", two_up

        mapping: dict[str, int] = {}
        remarks_col: int | None = None
        method_col: int | None = None
        for c_idx, cell in enumerate(row):
            role = match_header_role(cell)
            if role == "remarks" and remarks_col is None:
                remarks_col = c_idx
                continue
            if role == "method" and method_col is None:
                method_col = c_idx
                continue
            if role and role not in skip_roles and role not in mapping:
                mapping[role] = c_idx

        if "antibiotic" in mapping and (
            "sensitivity" in mapping or "mic" in mapping or "serial_number" in mapping
        ):
            if "sensitivity" not in mapping:
                if "result_flag" in mapping:
                    mapping["sensitivity"] = mapping.pop("result_flag")
                elif "mic" in mapping:
                    mapping["sensitivity"] = mapping["mic"]
            if method_col is not None:
                mapping["method"] = method_col
            return r_idx, r_idx + 1, mapping, row, "antibiotic_sensitivity", []

        has_metadata_in_row = any(
            ":" in cell and classify_metadata_key(cell.split(":", 1)[0])
            for cell in row
        )
        if not has_metadata_in_row and r_idx + 1 < len(text_grid):
            next_row = text_grid[r_idx + 1]
            next_roles = {
                c_idx: match_header_role(cell)
                for c_idx, cell in enumerate(next_row)
                if normalize_inline_text(cell)
            }
            sub_recognized = [
                r
                for r in next_roles.values()
                if r
                in {
                    "parameter",
                    "value",
                    "unit",
                    "reference_range",
                    "result_flag",
                    "antibiotic",
                    "sensitivity",
                    "serial_number",
                }
            ]
            has_data_values = any(
                is_plausible_result_value(cell)
                for cell in next_row
                if normalize_inline_text(cell) and match_header_role(cell) is None
            )
            if (
                sub_recognized
                and not has_data_values
                and (
                    mapping
                    or (
                        "parameter" not in next_roles.values()
                        and "antibiotic" not in next_roles.values()
                    )
                )
            ):
                merged_mapping: dict[str, int] = {}
                max_len = max(len(row), len(next_row))
                merged_texts: list[str] = []
                merged_remarks_col: int | None = None
                merged_method_col: int | None = None
                for c_idx in range(max_len):
                    top = row[c_idx] if c_idx < len(row) else ""
                    bot = next_row[c_idx] if c_idx < len(next_row) else ""
                    combined = f"{top} {bot}".strip()
                    merged_texts.append(bot or top)
                    role = (
                        match_header_role(bot)
                        or match_header_role(combined)
                        or match_header_role(top)
                    )
                    if role == "remarks" and merged_remarks_col is None:
                        merged_remarks_col = c_idx
                        continue
                    if role == "method" and merged_method_col is None:
                        merged_method_col = c_idx
                        continue
                    if role and role not in skip_roles and role not in merged_mapping:
                        merged_mapping[role] = c_idx
                if "antibiotic" in merged_mapping and (
                    "sensitivity" in merged_mapping or "mic" in merged_mapping or "serial_number" in merged_mapping
                ):
                    if "sensitivity" not in merged_mapping:
                        if "result_flag" in merged_mapping:
                            merged_mapping["sensitivity"] = merged_mapping.pop("result_flag")
                        elif "mic" in merged_mapping:
                            merged_mapping["sensitivity"] = merged_mapping["mic"]
                    if merged_method_col is not None:
                        merged_mapping["method"] = merged_method_col
                    return r_idx, r_idx + 2, merged_mapping, merged_texts, "antibiotic_sensitivity", []
                if "parameter" not in merged_mapping and len(merged_mapping) >= 2 and any(
                    k in merged_mapping for k in ("value", "unit", "reference_range")
                ):
                    if 0 not in merged_mapping.values() and 0 != merged_remarks_col and row:
                        h0 = normalize_inline_text(row[0])
                        if h0 and len(h0.split()) <= 4 and re.search(r"[A-Za-z]", h0) and not re.search(r"\d", h0):
                            merged_mapping["parameter"] = 0
                if "parameter" in merged_mapping and (
                    "value" in merged_mapping
                    or "unit" in merged_mapping
                    or "reference_range" in merged_mapping
                ):
                    if "result_flag" not in merged_mapping and merged_remarks_col is not None:
                        rem_vals = [
                            normalize_inline_text(text_grid[rr][merged_remarks_col]).lower()
                            for rr in range(r_idx + 2, len(text_grid))
                            if merged_remarks_col < len(text_grid[rr])
                            and normalize_optional_value(text_grid[rr][merged_remarks_col])
                        ]
                        if rem_vals and all(v in FLAG_TOKENS for v in rem_vals):
                            merged_mapping["result_flag"] = merged_remarks_col
                        else:
                            merged_mapping["remarks"] = merged_remarks_col
                    return r_idx, r_idx + 2, merged_mapping, merged_texts, "laboratory_parameters", []

        if "parameter" not in mapping and len(mapping) >= 2 and any(
            k in mapping for k in ("value", "unit", "reference_range")
        ):
            if 0 not in mapping.values() and 0 != remarks_col and row:
                h0 = normalize_inline_text(row[0])
                if h0 and len(h0.split()) <= 4 and re.search(r"[A-Za-z]", h0) and not re.search(r"\d", h0):
                    mapping["parameter"] = 0

        if "parameter" in mapping and (
            "value" in mapping or "unit" in mapping or "reference_range" in mapping
        ):
            if "result_flag" not in mapping and remarks_col is not None:
                rem_vals = [
                    normalize_inline_text(text_grid[rr][remarks_col]).lower()
                    for rr in range(r_idx + 1, len(text_grid))
                    if remarks_col < len(text_grid[rr])
                    and normalize_optional_value(text_grid[rr][remarks_col])
                ]
                if rem_vals and all(v in FLAG_TOKENS for v in rem_vals):
                    mapping["result_flag"] = remarks_col
                else:
                    mapping["remarks"] = remarks_col
            return r_idx, r_idx + 1, mapping, row, "laboratory_parameters", []

    return None, 0, None, None, "laboratory_parameters", []


def _is_reference_legend_table(
    text_grid: list[list[str]],
    header_idx: int | None,
    mapping: dict[str, int] | None,
) -> bool:
    """
    Detect non-patient cutoff/grading/interpretation legend tables (e.g. 'Desirable | <200', 'Borderline | 200-239').
    """
    if not text_grid:
        return False

    # Case A: Header row contains legend vocabulary and NO 'value'/'result' column
    if mapping is None and len(text_grid) >= 2:
        top_norm = [normalize_header_token(c) for c in text_grid[0] if normalize_inline_text(c)]
        if top_norm and any(tok in _LEGEND_HEADER_KEYWORDS for tok in top_norm):
            has_lab_value_hdr = any(match_header_role(c) == "value" for c in text_grid[0])
            if not has_lab_value_hdr:
                return True

    # Case B: Headerless 2-column cutoff legend where column 1 consists predominantly of strict intervals/inequalities
    if header_idx is None and len(text_grid) >= 2:
        non_empty_rows = [r for r in text_grid if sum(1 for c in r if normalize_inline_text(c)) >= 2]
        max_cols = max((len(r) for r in non_empty_rows), default=0)
        if max_cols == 2 and len(non_empty_rows) >= 2:
            col1_vals = [
                normalize_optional_value(r[1])
                for r in non_empty_rows
                if len(r) > 1
            ]
            col1_nonempty = [v for v in col1_vals if v is not None]
            if col1_nonempty:
                interval_hits = sum(
                    1
                    for v in col1_nonempty
                    if is_strict_interval_range(v)
                    or (
                        # Also detect "<100 mg/dL", ">=240 mg/dL" cutoff bounds mixed with a - b intervals
                        re.match(r"^(?:<=|>=|[<>≤≥])\s*\d", v) is not None
                    )
                )
                dash_range_hits = sum(
                    1 for v in col1_nonempty if re.search(r"\d\s*(?:[-–—]|\bto\b)\s*\d", v, re.IGNORECASE)
                )
                # At least one explicit interval and majority bounds/intervals -> cutoff legend, not patient results
                if dash_range_hits >= 1 and interval_hits / len(col1_nonempty) >= 0.75:
                    return True

    return False


def _is_descriptive_narrative_table(
    text_grid: list[list[str]],
    raw_grid: list[list[str]],
    header_idx: int | None,
    start_row: int,
    mapping: dict[str, int] | None,
) -> bool:
    """
    Detect tables holding descriptive clinical prose/narrative rows (e.g. '| Section | Findings |')
    rather than numeric/qualitative lab parameters.
    """
    data_rows = text_grid[start_row:] if header_idx is not None else text_grid
    if not data_rows:
        return False

    # Never steal tables that already map unit or reference_range columns or contain structured lab sublines
    if mapping and any(k in mapping for k in ("unit", "reference_range", "result_flag")):
        return False
    for r in raw_grid:
        for cell in r:
            if "\n" in cell and parse_multiline_cell_details(cell):
                return False

    max_cols = max((len(r) for r in data_rows), default=0)
    if max_cols not in (2, 3):
        return False

    # Check if headers look like prose/narrative or field-record columns ("Description | Findings", "Field | Recorded content | ...")
    header_looks_narrative = False
    if header_idx is not None:
        hdr_tokens = [normalize_header_token(c) for c in text_grid[header_idx] if normalize_inline_text(c)]
        if len(hdr_tokens) >= 2 and all(t in _NARRATIVE_TABLE_HEADERS for t in hdr_tokens):
            header_looks_narrative = True
    elif len(text_grid) >= 2:
        row0_tokens = [normalize_header_token(c) for c in text_grid[0] if normalize_inline_text(c)]
        if len(row0_tokens) >= 2 and row0_tokens[0] in {"field", "item", "attribute", "section", "description"} and all(
            t in _NARRATIVE_TABLE_HEADERS for t in row0_tokens
        ):
            header_looks_narrative = True
            data_rows = text_grid[1:]

    val_col = mapping["value"] if (mapping and "value" in mapping) else 1
    right_vals = [
        normalize_inline_text(r[val_col])
        for r in data_rows
        if val_col < len(r) and normalize_inline_text(r[val_col])
    ]
    if not right_vals:
        return header_looks_narrative

    plausible_lab_hits = sum(1 for v in right_vals if is_plausible_result_value(v))
    prose_hits = sum(
        1
        for v in right_vals
        if len(v.split()) >= 5 and not is_plausible_result_value(v) and not is_plausible_range(v)
    )
    if header_looks_narrative and plausible_lab_hits <= 1:
        return True
    if max_cols == 2 and prose_hits >= max(1, (len(right_vals) + 1) // 2) and plausible_lab_hits == 0:
        return True
    return False


def _extract_narrative_from_table_grid(
    text_grid: list[list[str]],
    start_row: int,
    table_index: int,
    source_type: ParameterSourceType,
    is_textbox: bool,
    is_nested: bool,
    active_section: str | None,
    metadata_fields: dict[str, str] | None = None,
    raw_metadata_entries: list[str] | None = None,
) -> list[NarrativeFinding]:
    """Convert non-metadata descriptive/field tables cleanly into NarrativeFindings or metadata."""
    findings: list[NarrativeFinding] = []
    # Skip header row if it's a descriptive Field/Section table header
    effective_start = start_row
    if effective_start == 0 and text_grid:
        row0_tokens = [normalize_header_token(c) for c in text_grid[0] if normalize_inline_text(c)]
        if row0_tokens and all(t in _NARRATIVE_TABLE_HEADERS for t in row0_tokens):
            effective_start = 1

    for r_idx in range(effective_start, len(text_grid)):
        row = text_grid[r_idx]
        non_empty = [normalize_inline_text(c) for c in row if normalize_inline_text(c)]
        if not non_empty:
            continue
        label = normalize_inline_text(row[0]).rstrip(":") if len(row) >= 2 and normalize_inline_text(row[0]) else "Clinical Finding"
        text_raw = normalize_inline_text(row[1]) if len(row) >= 2 else non_empty[0]

        if is_administrative_noise(text_raw) or is_administrative_noise(label):
            continue

        status: NarrativeFindingStatus
        text_out: str | None
        evidence_note: str | None = None
        if is_template_placeholder(text_raw):
            status = "template_placeholder"
            text_out = text_raw
        elif not text_raw or classify_missing_token(text_raw) is not None:
            status = "missing_value"
            text_out = None
        elif is_instruction_or_protocol_boilerplate(text_raw):
            status = "uncertain_boilerplate"
            text_out = text_raw
            evidence_note = "Procedural instruction or protocol text preserved from table."
        else:
            status = "reported"
            text_out = text_raw
            meta_k = classify_metadata_key(label)
            if meta_k and metadata_fields is not None:
                metadata_fields.setdefault(meta_k, text_raw)
                if raw_metadata_entries is not None:
                    raw_metadata_entries.append(f"{label}: {text_raw}")

        loc_prefix = "Text Box Table" if is_textbox else ("Nested Table" if is_nested else "Table")
        findings.append(
            NarrativeFinding(
                label=label,
                text=text_out,
                section=active_section,
                status=status,
                evidence_note=evidence_note,
                source_location=SourceLocation(
                    source_type=source_type,
                    table_index=table_index,
                    row_index=r_idx,
                    location_label=f"{loc_prefix} {table_index + 1}, Row {r_idx + 1}",
                ),
                raw_text=" | ".join(t or "-" for t in row),
            )
        )
    return findings


def _supplement_unmapped_columns_from_content(
    text_grid: list[list[str]],
    start_row: int,
    mapping: dict[str, int],
    spacers: set[int],
) -> tuple[dict[str, int], set[str]]:
    """Map unmapped unit/range/flag columns strictly by non-conflicting content evidence."""
    data_rows = text_grid[start_row:]
    if not data_rows:
        return mapping, set()

    max_cols = max((len(r) for r in data_rows), default=0)
    used_cols = set(mapping.values()) | spacers
    updated = dict(mapping)
    inferred_roles: set[str] = set()

    for col_idx in range(max_cols):
        if col_idx in used_cols:
            continue
        vals = [
            normalize_optional_value(r[col_idx]) if col_idx < len(r) else None
            for r in data_rows
        ]
        non_empty = [v for v in vals if v is not None]
        if not non_empty:
            continue
        denom = len(non_empty)

        range_ratio = sum(1 for v in non_empty if is_plausible_range(v)) / denom
        unit_ratio = sum(1 for v in non_empty if looks_like_unit_token(v)) / denom
        flag_ratio = sum(1 for v in non_empty if is_flag_token(v)) / denom

        if "reference_range" not in updated and range_ratio >= 0.5:
            updated["reference_range"] = col_idx
            inferred_roles.add("reference_range")
            used_cols.add(col_idx)
        elif "unit" not in updated and unit_ratio >= 0.5:
            updated["unit"] = col_idx
            inferred_roles.add("unit")
            used_cols.add(col_idx)
        elif "result_flag" not in updated and flag_ratio >= 0.8:
            updated["result_flag"] = col_idx
            inferred_roles.add("result_flag")
            used_cols.add(col_idx)

    return updated, inferred_roles


def infer_headerless_columns(
    text_grid: list[list[str]],
) -> tuple[dict[str, int] | None, bool]:
    """
    Dynamically infer column roles across arbitrary headerless column orderings.

    Weights both purity and row coverage so sparse vertically-merged category columns do not hijack 'parameter',
    and refuses to force prose/unknown tables into fake laboratory parameters.
    """
    spacers = _find_spacer_columns(text_grid, 0)
    data_rows = [
        r for r in text_grid if sum(1 for ci, c in enumerate(r) if ci not in spacers and normalize_inline_text(c)) >= 2
    ]
    if not data_rows:
        return None, False
    total_rows = len(data_rows)
    max_cols = max((len(r) for r in data_rows), default=0)
    effective_cols = max_cols - len(spacers)
    if effective_cols < 2:
        return None, False

    col_scores: list[dict[str, float]] = []
    for col_idx in range(max_cols):
        if col_idx in spacers:
            col_scores.append(
                {"nonempty": 0.0, "range": 0.0, "flag": 0.0, "unit": 0.0, "value": 0.0, "param": 0.0, "weighted_param": 0.0, "is_category": 0.0}
            )
            continue
        vals = [
            normalize_optional_value(r[col_idx]) if col_idx < len(r) else None
            for r in data_rows
        ]
        non_empty = [v for v in vals if v is not None]
        denom = len(non_empty)
        if denom == 0:
            col_scores.append(
                {"nonempty": 0.0, "range": 0.0, "flag": 0.0, "unit": 0.0, "value": 0.0, "param": 0.0, "weighted_param": 0.0, "is_category": 0.0}
            )
            continue

        range_hits = sum(1 for v in non_empty if is_plausible_range(v))
        flag_hits = sum(1 for v in non_empty if is_flag_token(v))
        unit_hits = sum(1 for v in non_empty if looks_like_unit_token(v))
        val_hits = sum(
            1
            for v in non_empty
            if is_plausible_result_value(v)
            and not looks_like_date_or_id_value(v)
            and not (is_plausible_range(v) and re.search(r"\d\s*(?:[-–—]|\bto\b)\s*\d", v, re.IGNORECASE))
        )
        param_hits = sum(
            1
            for v in non_empty
            if re.search(r"[A-Za-z]", v)
            and not looks_like_unit_token(v)
            and not is_flag_token(v)
            and not is_qualitative_result(v)
            and not is_plausible_range(v)
            and not is_plausible_result_value(v)
            and not is_metadata_label(v)
            and len(v.split()) <= 6
        )
        coverage = denom / total_rows
        purity_param = param_hits / denom
        distinct_ratio = len({v.lower() for v in non_empty}) / denom
        # A column repeating the exact same text on every row (e.g. merged category 'Lipids') is a category, not distinct parameter names
        is_constant_category = denom >= 2 and len({v.lower() for v in non_empty}) == 1
        col_scores.append(
            {
                "nonempty": float(denom),
                "range": range_hits / denom,
                "flag": flag_hits / denom,
                "unit": unit_hits / denom,
                "value": val_hits / denom,
                "param": purity_param,
                "weighted_param": (0.0 if is_constant_category else purity_param * (0.4 + 0.3 * coverage + 0.3 * distinct_ratio)),
                "is_category": 1.0 if is_constant_category else 0.0,
            }
        )

    mapping: dict[str, int] = {}
    used_cols: set[int] = set(spacers)
    is_ambig = False

    # 0. Identify sequential serial-number columns FIRST so serials are never mapped as observed values
    for c in range(max_cols):
        if c in used_cols:
            continue
        vals = [
            normalize_optional_value(r[c]) if c < len(r) else None
            for r in data_rows
        ]
        non_empty_vals = [v for v in vals if v is not None]
        if is_serial_sequence_column(non_empty_vals):
            mapping["serial_number"] = c
            used_cols.add(c)
            break

    # 1. Pick Flag column
    flag_cands = [
        (col_scores[c]["flag"], c)
        for c in range(max_cols)
        if c not in used_cols and col_scores[c]["nonempty"] > 0 and col_scores[c]["flag"] >= 0.8
    ]
    if flag_cands:
        flag_cands.sort(reverse=True)
        mapping["result_flag"] = flag_cands[0][1]
        used_cols.add(flag_cands[0][1])

    # 2. Pick Value column
    val_cands = [
        (col_scores[c]["value"], c)
        for c in range(max_cols)
        if c not in used_cols and col_scores[c]["nonempty"] > 0 and col_scores[c]["value"] >= 0.5
    ]
    if val_cands:
        val_cands.sort(key=lambda x: (x[0], -x[1]), reverse=True)
        mapping["value"] = val_cands[0][1]
        used_cols.add(val_cands[0][1])

    # 3. Pick Reference Range column
    range_cands = [
        (col_scores[c]["range"], c)
        for c in range(max_cols)
        if c not in used_cols and col_scores[c]["nonempty"] > 0 and col_scores[c]["range"] >= 0.5
    ]
    if range_cands:
        range_cands.sort(key=lambda x: (x[0], -x[1]), reverse=True)
        mapping["reference_range"] = range_cands[0][1]
        used_cols.add(range_cands[0][1])

    # 4. Pick Unit column
    unit_cands = [
        (col_scores[c]["unit"], c)
        for c in range(max_cols)
        if c not in used_cols and col_scores[c]["nonempty"] > 0 and col_scores[c]["unit"] >= 0.5
    ]
    if unit_cands:
        unit_cands.sort(key=lambda x: (x[0], -x[1]), reverse=True)
        mapping["unit"] = unit_cands[0][1]
        used_cols.add(unit_cands[0][1])

    # 5. Pick Parameter column weighted by row density/coverage
    param_cands = [
        (col_scores[c]["weighted_param"], col_scores[c]["param"], col_scores[c]["nonempty"], c)
        for c in range(max_cols)
        if c not in used_cols and col_scores[c]["nonempty"] > 0 and col_scores[c]["param"] >= 0.5
    ]
    if param_cands:
        param_cands.sort(key=lambda x: (x[0], x[1], x[2], -x[3]), reverse=True)
        mapping["parameter"] = param_cands[0][3]
        used_cols.add(param_cands[0][3])

    # Allow blank result column inference ONLY when unit or reference_range is already confidently present
    if "parameter" in mapping and "value" not in mapping and (
        "unit" in mapping or "reference_range" in mapping
    ):
        empty_cands = [
            c for c in range(max_cols) if c not in used_cols and col_scores[c]["nonempty"] == 0
        ]
        if empty_cands:
            mapping["value"] = empty_cands[0]
            used_cols.add(empty_cands[0])
            is_ambig = True

    # Never hallucinate lab columns from generic 2-column prose without clear parameter + lab-result evidence
    if "parameter" not in mapping or "value" not in mapping:
        return None, True

    unassigned_active = [
        c
        for c in range(max_cols)
        if c not in used_cols and col_scores[c]["nonempty"] > 0
    ]
    # Sparse vertically-merged or constant category group columns are panel context, not ambiguity
    non_category_unassigned = [
        c
        for c in unassigned_active
        if not (
            col_scores[c]["is_category"] >= 1.0
            or (col_scores[c]["param"] >= 0.8 and col_scores[c]["nonempty"] <= max(1.0, total_rows * 0.4))
        )
    ]
    if effective_cols >= 3 and non_category_unassigned:
        is_ambig = True

    return mapping, is_ambig


def _extract_rows_with_mapping(
    text_grid: list[list[str]],
    raw_grid: list[list[str]],
    cell_grid: list[list],
    start_row: int,
    mapping: dict[str, int],
    header_texts: list[str] | None,
    has_explicit_headers: bool,
    is_ambiguous_table: bool,
    inferred_roles: set[str],
    table_index: int,
    source_type: ParameterSourceType,
    is_textbox: bool,
    is_nested: bool,
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
    active_section: str | None,
    row_offset: int = 0,
    para_provenance=None,
) -> tuple[list[CandidateRecord], str | None]:
    candidates: list[CandidateRecord] = []
    skip_next_row = False
    pending_param_prefix: str | None = None

    for r_idx in range(start_row, len(text_grid)):
        if skip_next_row:
            skip_next_row = False
            continue

        row_cells_aligned = cell_grid[r_idx]
        row_texts = text_grid[r_idx]
        row_raws = raw_grid[r_idx]
        non_empty = [t for t in row_texts if t and t != ":"]
        if not non_empty:
            pending_param_prefix = None
            continue

        if is_repeated_header_row(row_texts, header_texts):
            pending_param_prefix = None
            continue

        param_col = mapping["parameter"]
        first_cell = next((c for c in row_cells_aligned if c is not None), None)

        if len(non_empty) == 1 and (
            (first_cell is not None and first_cell.col_span > 1)
            or is_section_heading(non_empty[0])
            or is_likely_allcaps_banner(non_empty[0])
            or is_administrative_noise(non_empty[0])
            or is_metadata_label(non_empty[0])
        ):
            if is_section_heading(non_empty[0]) or is_likely_allcaps_banner(non_empty[0]):
                active_section = non_empty[0]
            pending_param_prefix = None
            continue

        if non_empty and all(
            ":" in cell_txt and extract_metadata_from_text(cell_txt, metadata_fields, raw_metadata_entries)
            for cell_txt in non_empty
        ):
            pending_param_prefix = None
            continue

        if (
            len(non_empty) == 1
            and param_col < len(row_texts)
            and row_texts[param_col] == non_empty[0]
            and not is_plausible_result_value(non_empty[0])
            and r_idx + 1 < len(text_grid)
            and sum(1 for c in text_grid[r_idx + 1] if c and c != ":") >= 2
        ):
            pending_param_prefix = (
                f"{pending_param_prefix} {non_empty[0]}"
                if pending_param_prefix
                else non_empty[0]
            )
            continue

        if len(non_empty) == 1 and not is_plausible_result_value(non_empty[0]):
            pending_param_prefix = None
            continue

        param_raw = row_texts[param_col] if param_col < len(row_texts) else ""
        if ":" in param_raw and extract_metadata_from_text(param_raw, metadata_fields, raw_metadata_entries):
            for other_txt in non_empty:
                if other_txt != param_raw:
                    extract_metadata_from_text(other_txt, metadata_fields, raw_metadata_entries)
            pending_param_prefix = None
            continue

        param_name = normalize_optional_value(param_raw)
        if not param_name or is_repeated_header_row([param_name], [header_texts[param_col]] if header_texts and param_col < len(header_texts) else None):
            pending_param_prefix = None
            continue

        if pending_param_prefix:
            param_name = f"{pending_param_prefix} {param_name}"
            pending_param_prefix = None

        if is_metadata_label(param_name) or is_administrative_noise(param_name):
            val_col_meta = mapping.get("value")
            meta_val = (
                row_texts[val_col_meta]
                if val_col_meta is not None and val_col_meta < len(row_texts)
                else ""
            )
            meta_key = classify_metadata_key(param_name)
            if meta_key and meta_val:
                metadata_fields.setdefault(meta_key, meta_val)
                raw_metadata_entries.append(f"{param_name}: {meta_val}")
            continue

        if (is_section_heading(param_name) or is_likely_allcaps_banner(param_name)) and len(non_empty) == 1:
            active_section = param_name
            continue

        # Wrapped parameter name continuation onto the next row
        if r_idx + 1 < len(text_grid):
            nxt_row = text_grid[r_idx + 1]
            nxt_cells = cell_grid[r_idx + 1]
            nxt_non_empty = [t for t in nxt_row if t and t != ":"]
            nxt_param = nxt_row[param_col] if param_col < len(nxt_row) else ""
            nxt_cell_obj = nxt_cells[param_col] if param_col < len(nxt_cells) else None
            if (
                len(nxt_non_empty) == 1
                and nxt_param == nxt_non_empty[0]
                and (nxt_cell_obj is None or nxt_cell_obj.col_span == 1)
                and not is_section_heading(nxt_param)
                and not is_likely_allcaps_banner(nxt_param)
                and not is_metadata_label(nxt_param)
                and not is_administrative_noise(nxt_param)
                and not is_plausible_result_value(nxt_param)
                and len(nxt_param.split()) <= 5
            ):
                param_name = f"{param_name} {nxt_param}"
                skip_next_row = True

        val_col = mapping.get("value")
        unit_col = mapping.get("unit")
        range_col = mapping.get("reference_range")
        flag_col = mapping.get("result_flag")
        remarks_col = mapping.get("remarks")

        raw_val = row_texts[val_col] if val_col is not None and val_col < len(row_texts) else None
        raw_val_multiline = row_raws[val_col] if val_col is not None and val_col < len(row_raws) else ""
        raw_unit = row_texts[unit_col] if unit_col is not None and unit_col < len(row_texts) else None
        raw_range = row_texts[range_col] if range_col is not None and range_col < len(row_texts) else None
        raw_flag = row_texts[flag_col] if flag_col is not None and flag_col < len(row_texts) else None
        raw_remarks = row_texts[remarks_col] if remarks_col is not None and remarks_col < len(row_texts) else None

        missing_reason = classify_missing_token(raw_val)
        value = normalize_optional_value(raw_val)
        unit = normalize_optional_value(raw_unit)
        ref_range = normalize_optional_value(raw_range)
        result_flag = normalize_optional_value(raw_flag)
        remarks_val = normalize_optional_value(raw_remarks)
        unit_inferred_inline = False
        range_inferred_inline = False
        flag_inferred_inline = False

        # Handle combined 'Unit / Reference' cells (e.g. '/HPF; 0–5' or 'Not Seen')
        if unit is not None and ref_range is None:
            if ";" in unit:
                u_parts = [p.strip() for p in unit.split(";", 1)]
                if len(u_parts) == 2 and looks_like_unit_token(u_parts[0]) and is_plausible_range(u_parts[1]):
                    unit = normalize_optional_value(u_parts[0])
                    ref_range = normalize_optional_value(u_parts[1])
                    range_inferred_inline = True
            elif not looks_like_unit_token(unit) and is_plausible_range(unit):
                ref_range = unit
                unit = None
                range_inferred_inline = True

        # Extract embedded expected range from remarks/comment column when no separate range column exists
        if ref_range is None and raw_remarks:
            rem_norm = normalize_inline_text(raw_remarks)
            exp_m = re.search(
                r"\bexpected\s*[:\-]?\s*([<>≤≥]?\s*\d+(?:\.\d+)?(?:\s*[-–—to]+\s*\d+(?:\.\d+)?)?(?:\s*/\s*[A-Za-z]+)?)",
                rem_norm,
                re.IGNORECASE,
            )
            if exp_m:
                ref_range = normalize_optional_value(exp_m.group(1))
                range_inferred_inline = True

        if "\n" in raw_val_multiline:
            cell_details = parse_multiline_cell_details(raw_val_multiline)
            if cell_details:
                if "value" in cell_details:
                    value = cell_details["value"]
                    missing_reason = cell_details.get("missing_reason")
                if unit is None and cell_details.get("unit"):
                    unit = cell_details["unit"]
                    unit_inferred_inline = True
                if ref_range is None and cell_details.get("reference_range"):
                    ref_range = cell_details["reference_range"]
                    range_inferred_inline = True
                if result_flag is None and cell_details.get("result_flag"):
                    result_flag = cell_details["result_flag"]
                    flag_inferred_inline = True

        if value is not None:
            rem_raw, extracted_range, extracted_flag, r_inf, f_inf = extract_inline_range_and_flag(
                value, existing_range=ref_range, existing_flag=result_flag
            )
            value = normalize_optional_value(rem_raw)
            if value is None:
                missing_reason = classify_missing_token(rem_raw)
            if r_inf and ref_range is None:
                ref_range = extracted_range
                range_inferred_inline = True
            if f_inf and result_flag is None:
                result_flag = extracted_flag
                flag_inferred_inline = True

        if unit is None and value is not None:
            split_val, split_unit = split_value_and_unit(value)
            if split_unit is not None:
                value, unit = split_val, split_unit
                unit_inferred_inline = True

        if value is None and unit is None and ref_range is None and result_flag is None:
            if missing_reason not in {"pending", "not_provided", "unavailable", "placeholder"}:
                continue

        if value is not None and looks_like_date_or_id_value(value):
            continue

        actual_row = r_idx + row_offset
        if para_provenance is not None:
            prefix = "Text Box, " if para_provenance.is_textbox else ""
            src_loc = SourceLocation(
                source_type=source_type,
                section_index=para_provenance.section_index,
                paragraph_index=para_provenance.paragraph_index,
                location_label=f"{prefix}Section {para_provenance.section_index + 1}, Paragraph {para_provenance.paragraph_index + 1}",
            )
        else:
            used_cells = sorted(
                {
                    c.cell_index
                    for col_idx in (param_col, val_col, unit_col, range_col, flag_col, remarks_col)
                    if col_idx is not None and col_idx < len(row_cells_aligned)
                    for c in [row_cells_aligned[col_idx]]
                    if c is not None
                }
            )
            if is_textbox:
                loc_label = f"Text Box Table {table_index + 1}, Row {actual_row + 1}"
            elif is_nested:
                loc_label = f"Nested Table {table_index + 1}, Row {actual_row + 1}"
            else:
                loc_label = f"Table {table_index + 1}, Row {actual_row + 1}"
            src_loc = SourceLocation(
                source_type=source_type,
                table_index=table_index,
                row_index=actual_row,
                cell_indices=used_cells,
                location_label=loc_label,
            )

        warnings: list[str] = []
        base_conf: ExtractionConfidence = (
            "low"
            if is_ambiguous_table
            else ("high" if has_explicit_headers else "medium")
        )
        status: ExtractionStatus = "ambiguous" if is_ambiguous_table else "complete"
        if is_ambiguous_table:
            warnings.append("Extracted from headerless table; verify column mapping.")

        f_conf = FieldConfidence(
            parameter=base_conf,
            value=None if value is None else base_conf,
            unit=(
                None
                if unit is None
                else (
                    "low"
                    if is_ambiguous_table
                    else ("medium" if (unit_inferred_inline or "unit" in inferred_roles or not has_explicit_headers) else "high")
                )
            ),
            reference_range=(
                None
                if ref_range is None
                else (
                    "low"
                    if is_ambiguous_table
                    else ("medium" if (range_inferred_inline or "reference_range" in inferred_roles or not has_explicit_headers) else "high")
                )
            ),
            result_flag=(
                None
                if result_flag is None
                else ("medium" if (flag_inferred_inline or "result_flag" in inferred_roles or not has_explicit_headers) else "high")
            ),
        )

        candidates.append(
            CandidateRecord(
                parameter=param_name,
                normalized_parameter=normalize_parameter_name(param_name),
                value=value,
                unit=unit,
                reference_range=ref_range,
                result_flag=result_flag,
                remarks=remarks_val,
                section_context=active_section,
                missing_reason=missing_reason if value is None else None,
                source_type=source_type,
                source_location=src_loc,
                raw_text=" | ".join(t or "-" for t in row_texts if t or len(row_texts) <= 6),
                extraction_status=status,
                confidence=base_conf,
                field_confidence=f_conf,
                validation_warnings=warnings,
            )
        )

    return candidates, active_section


def matches_continuation_table(
    text_grid: list[list[str]],
    prev_ctx: dict | None,
) -> bool:
    """Return True if a headerless table continues the preceding table's layout across a page break."""
    if not prev_ctx or not text_grid:
        return False
    data_rows = [r for r in text_grid if any(normalize_inline_text(c) for c in r)]
    if not data_rows:
        return False
    num_cols = max((len(r) for r in data_rows), default=0)
    if num_cols != prev_ctx["num_cols"]:
        return False

    prev_kind = prev_ctx["kind"]
    prev_map = prev_ctx["mapping"]

    if prev_kind == "antibiotic_sensitivity":
        abx_col = prev_map.get("antibiotic")
        ser_col = prev_map.get("serial_number")
        if abx_col is None or abx_col >= num_cols:
            return False
        abx_vals = [
            normalize_optional_value(r[abx_col])
            for r in data_rows
            if abx_col < len(r)
        ]
        abx_nonempty = [v for v in abx_vals if v]
        if not abx_nonempty:
            return False
        alpha_ratio = sum(1 for v in abx_nonempty if re.search(r"[A-Za-z]", v)) / len(abx_nonempty)
        if alpha_ratio < 0.7:
            return False
        if ser_col is not None and ser_col < num_cols:
            ser_vals = [
                normalize_optional_value(r[ser_col])
                for r in data_rows
                if ser_col < len(r)
            ]
            ser_nonempty = [v for v in ser_vals if v]
            if ser_nonempty and not all(v.isdigit() for v in ser_nonempty):
                return False
        return True

    if prev_kind == "laboratory_parameters":
        p_col = prev_map.get("parameter")
        if p_col is None or p_col >= num_cols:
            return False
        p_vals = [normalize_optional_value(r[p_col]) for r in data_rows if p_col < len(r)]
        p_nonempty = [v for v in p_vals if v]
        if not p_nonempty:
            return False
        alpha_ratio = sum(1 for v in p_nonempty if re.search(r"[A-Za-z]", v)) / len(p_nonempty)
        return alpha_ratio >= 0.7

    return False


def extract_susceptibility_entries_from_grid(
    text_grid: list[list[str]],
    cell_grid: list[list],
    start_row: int,
    mapping: dict[str, int],
    header_texts: list[str] | None,
    table_index: int,
    source_type: ParameterSourceType,
    is_textbox: bool,
    is_nested: bool,
    confidence: ExtractionConfidence = "high",
) -> list[AntibioticSensitivityEntry]:
    entries: list[AntibioticSensitivityEntry] = []
    abx_col = mapping["antibiotic"]
    ser_col = mapping.get("serial_number")
    sens_col = mapping.get("sensitivity")
    mic_col = mapping.get("mic")
    method_col = mapping.get("method")

    for r_idx in range(start_row, len(text_grid)):
        row_texts = text_grid[r_idx]
        non_empty = [t for t in row_texts if t]
        if not non_empty:
            continue
        if is_repeated_header_row(row_texts, header_texts):
            continue

        abx_raw = row_texts[abx_col] if abx_col < len(row_texts) else ""
        antibiotic = normalize_optional_value(abx_raw)
        if not antibiotic or match_header_role(antibiotic) == "antibiotic":
            continue
        if is_section_heading(antibiotic) or is_administrative_noise(antibiotic):
            continue
        if len(non_empty) == 1 and is_likely_allcaps_banner(antibiotic):
            continue

        ser_raw = (
            row_texts[ser_col]
            if ser_col is not None and ser_col < len(row_texts)
            else None
        )
        serial_number = normalize_optional_value(ser_raw)

        sens_raw = (
            row_texts[sens_col]
            if sens_col is not None and sens_col < len(row_texts)
            else None
        )
        sensitivity = normalize_optional_value(sens_raw)

        mic_raw = (
            row_texts[mic_col]
            if mic_col is not None and mic_col < len(row_texts) and mic_col != sens_col
            else None
        )
        mic_val = normalize_optional_value(mic_raw)

        method_raw = (
            row_texts[method_col]
            if method_col is not None and method_col < len(row_texts)
            else None
        )
        method_val = normalize_optional_value(method_raw)

        row_cells = cell_grid[r_idx]
        used_cells = sorted(
            {
                c.cell_index
                for col_idx in (ser_col, abx_col, sens_col, mic_col, method_col)
                if col_idx is not None and col_idx < len(row_cells)
                for c in [row_cells[col_idx]]
                if c is not None
            }
        )
        if is_textbox:
            loc_label = f"Text Box Table {table_index + 1}, Row {r_idx + 1}"
        elif is_nested:
            loc_label = f"Nested Table {table_index + 1}, Row {r_idx + 1}"
        else:
            loc_label = f"Table {table_index + 1}, Row {r_idx + 1}"

        entries.append(
            AntibioticSensitivityEntry(
                serial_number=serial_number,
                antibiotic=antibiotic,
                sensitivity=sensitivity,
                mic=mic_val,
                method=method_val,
                source_location=SourceLocation(
                    source_type=source_type,
                    table_index=table_index,
                    row_index=r_idx,
                    cell_indices=used_cells,
                    location_label=loc_label,
                ),
                extraction_status="complete" if (sensitivity is not None or mic_val is not None) else "partial",
                confidence=confidence,
                raw_text=" | ".join(t or "-" for t in row_texts),
            )
        )

    return entries


def extract_single_table_grid(
    text_grid: list[list[str]],
    raw_grid: list[list[str]],
    cell_grid: list[list],
    table_index: int,
    source_type: ParameterSourceType,
    is_textbox: bool,
    is_nested: bool,
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
    global_warnings: list[str],
    antibiotic_panels_out: list[AntibioticSensitivityPanel],
    narrative_findings_out: list[NarrativeFinding],
    prev_table_ctx: dict | None = None,
    active_section: str | None = None,
    para_provenance=None,
) -> tuple[list[CandidateRecord], dict | None]:
    """Classify and extract a single grid (Word table or pseudo-table paragraph block)."""
    if not text_grid:
        return [], prev_table_ctx

    if is_metadata_table(text_grid):
        record_metadata_table(text_grid, metadata_fields, raw_metadata_entries)
        return [], None

    header_idx, start_row, mapping, header_texts, table_kind, multi_mappings = detect_table_header(text_grid)
    is_continuation = False

    if mapping is None and matches_continuation_table(text_grid, prev_table_ctx):
        mapping = prev_table_ctx["mapping"]
        table_kind = prev_table_ctx["kind"]
        header_texts = prev_table_ctx["header_texts"]
        multi_mappings = prev_table_ctx.get("multi_mappings", [])
        start_row = 0
        is_continuation = True

    if header_idx is not None and header_idx > 0:
        for pre_r in range(header_idx):
            pre_cells = [t for t in text_grid[pre_r] if t]
            for cell_txt in pre_cells:
                extract_metadata_from_text(cell_txt, metadata_fields, raw_metadata_entries)
            if len(pre_cells) == 1 and (
                is_section_heading(pre_cells[0]) or is_likely_allcaps_banner(pre_cells[0])
            ):
                active_section = pre_cells[0]

    # 1. Susceptibility panel path
    if table_kind == "antibiotic_sensitivity" and mapping is not None:
        entries = extract_susceptibility_entries_from_grid(
            text_grid=text_grid,
            cell_grid=cell_grid,
            start_row=start_row,
            mapping=mapping,
            header_texts=header_texts,
            table_index=table_index,
            source_type=source_type,
            is_textbox=is_textbox,
            is_nested=is_nested,
            confidence="medium" if para_provenance is not None else "high",
        )
        next_ctx = prev_table_ctx
        if entries:
            if is_continuation and antibiotic_panels_out:
                target_panel = antibiotic_panels_out[-1]
                target_panel.entries.extend(entries)
                target_panel.total_count = len(target_panel.entries)
                target_panel.reported_count = sum(1 for e in target_panel.entries if e.sensitivity is not None)
                target_panel.missing_count = target_panel.total_count - target_panel.reported_count
            else:
                rep_cnt = sum(1 for e in entries if e.sensitivity is not None)
                antibiotic_panels_out.append(
                    AntibioticSensitivityPanel(
                        panel_name=(
                            active_section
                            if (active_section and ("antibiotic" in active_section.lower() or "susceptibility" in active_section.lower()))
                            else "Antibiotic Sensitivity"
                        ),
                        entries=entries,
                        total_count=len(entries),
                        reported_count=rep_cnt,
                        missing_count=len(entries) - rep_cnt,
                    )
                )
            next_ctx = {
                "kind": "antibiotic_sensitivity",
                "mapping": mapping,
                "header_texts": header_texts,
                "num_cols": max((len(r) for r in text_grid), default=0),
            }
        return [], next_ctx

    # 2. Check non-parameter legend/cutoff tables or descriptive narrative tables BEFORE fallback mapping
    if not is_continuation:
        if _is_reference_legend_table(text_grid, header_idx, mapping):
            global_warnings.append(
                f"Table {table_index + 1} appears to be a reference/cutoff legend rather than patient test results and was excluded from parameter extraction."
            )
            return [], None

        if _is_descriptive_narrative_table(text_grid, raw_grid, header_idx, start_row, mapping):
            narr = _extract_narrative_from_table_grid(
                text_grid=text_grid,
                start_row=start_row,
                table_index=table_index,
                source_type=source_type,
                is_textbox=is_textbox,
                is_nested=is_nested,
                active_section=active_section,
                metadata_fields=metadata_fields,
                raw_metadata_entries=raw_metadata_entries,
            )
            narrative_findings_out.extend(narr)
            return [], None

    # 3. Handle two-up multi-group tables (e.g. Param | Value | Unit | Range | Param | Value | Unit | Range)
    if multi_mappings and len(multi_mappings) >= 2:
        all_multi: list[CandidateRecord] = []
        for sub_map in multi_mappings:
            sub_cands, active_section = _extract_rows_with_mapping(
                text_grid=text_grid,
                raw_grid=raw_grid,
                cell_grid=cell_grid,
                start_row=start_row,
                mapping=sub_map,
                header_texts=header_texts,
                has_explicit_headers=True,
                is_ambiguous_table=False,
                inferred_roles=set(),
                table_index=table_index,
                source_type=source_type,
                is_textbox=is_textbox,
                is_nested=is_nested,
                metadata_fields=metadata_fields,
                raw_metadata_entries=raw_metadata_entries,
                active_section=active_section,
                para_provenance=para_provenance,
            )
            all_multi.extend(sub_cands)
        return all_multi, {
            "kind": "laboratory_parameters",
            "mapping": multi_mappings[0],
            "header_texts": header_texts,
            "multi_mappings": multi_mappings,
            "num_cols": max((len(r) for r in text_grid), default=0),
        }

    spacers = _find_spacer_columns(text_grid, start_row)
    is_ambiguous_table = False
    inferred_roles: set[str] = set()
    has_explicit_headers = (header_idx is not None) or is_continuation

    if mapping is None:
        mapping, is_ambiguous_table = infer_headerless_columns(text_grid)
        if mapping is None:
            global_warnings.append(
                f"Table {table_index + 1} has an unrecognized structure and was preserved in raw text."
            )
            return [], None
        global_warnings.append(
            f"Table {table_index + 1} has no explicit header row; column roles were inferred cautiously."
        )
    else:
        mapping, inferred_roles = _supplement_unmapped_columns_from_content(
            text_grid, start_row, mapping, spacers
        )

    candidates, _ = _extract_rows_with_mapping(
        text_grid=text_grid,
        raw_grid=raw_grid,
        cell_grid=cell_grid,
        start_row=start_row,
        mapping=mapping,
        header_texts=header_texts,
        has_explicit_headers=has_explicit_headers,
        is_ambiguous_table=is_ambiguous_table,
        inferred_roles=inferred_roles,
        table_index=table_index,
        source_type=source_type,
        is_textbox=is_textbox,
        is_nested=is_nested,
        metadata_fields=metadata_fields,
        raw_metadata_entries=raw_metadata_entries,
        active_section=active_section,
        para_provenance=para_provenance,
    )

    next_ctx = {
        "kind": "laboratory_parameters",
        "mapping": mapping,
        "header_texts": header_texts,
        "num_cols": max((len(r) for r in text_grid), default=0),
    }
    return candidates, next_ctx
