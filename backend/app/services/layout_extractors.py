"""Unified document-order layout coordinator orchestrating tables, nested tables, paragraphs, and narratives."""

from app.schemas.report import (
    AntibioticSensitivityPanel,
    NarrativeFinding,
    ParameterSourceType,
)
from app.services.clinical_value_parser import (
    FLAG_TOKENS,
    QUALITATIVE_RESULT_TOKENS,
    extract_inline_flag,
    is_plausible_range,
    is_plausible_result_value,
    is_qualitative_result,
    looks_like_unit_token,
    split_value_and_unit,
)
from app.services.docx_extractor import (
    ExtractedDocxData,
    ExtractedHeaderFooterItem,
    ExtractedParagraphItem,
    ExtractedTableItem,
)
from app.services.extraction_models import CandidateRecord, LayoutExtractionOutput
from app.services.metadata_classifier import (
    classify_metadata_key,
    is_microbiology_section,
)
from app.services.paragraph_extractor import (
    ParagraphContextState,
    extract_from_paragraph_stream,
)
from app.services.table_extractor import (
    build_aligned_table_grid,
    extract_metadata_from_text,
    extract_single_table_grid,
)
from app.services.text_normalizer import normalize_inline_text

__all__ = [
    "CandidateRecord",
    "FLAG_TOKENS",
    "LayoutExtractionOutput",
    "QUALITATIVE_RESULT_TOKENS",
    "extract_all_layouts",
    "extract_inline_flag",
    "is_plausible_range",
    "is_plausible_result_value",
    "is_qualitative_result",
    "looks_like_unit_token",
    "split_value_and_unit",
]


def _extract_metadata_from_headers_footers(
    headers_footers: list[ExtractedHeaderFooterItem],
    metadata_fields: dict[str, str],
    raw_entries: list[str],
) -> None:
    for hf in headers_footers:
        for para in hf.paragraphs:
            extract_metadata_from_text(para, metadata_fields, raw_entries)
        for tbl_rows in hf.tables:
            for row in tbl_rows:
                clean_tokens = [normalize_inline_text(c) for c in row if normalize_inline_text(c) != ":"]
                for idx in range(0, len(clean_tokens) - 1, 2):
                    key = classify_metadata_key(clean_tokens[idx])
                    val = clean_tokens[idx + 1]
                    if key and val:
                        metadata_fields.setdefault(key, val)
                        raw_entries.append(f"{clean_tokens[idx]}: {val}")


def _process_table_and_nested(
    table_item: ExtractedTableItem,
    nested_by_parent: dict[int, list[ExtractedTableItem]],
    metadata_fields: dict[str, str],
    raw_metadata_entries: list[str],
    global_warnings: list[str],
    antibiotic_panels_out: list[AntibioticSensitivityPanel],
    narrative_findings_out: list[NarrativeFinding],
    candidates_out: list[CandidateRecord],
    prev_table_ctx: dict | None,
    active_section: str | None,
) -> dict | None:
    text_grid, raw_grid, cell_grid = build_aligned_table_grid(table_item.rows)
    next_ctx = prev_table_ctx
    if text_grid:
        if table_item.is_textbox:
            source_type: ParameterSourceType = "textbox"
        elif table_item.is_nested:
            source_type = "nested_table"
        else:
            source_type = "table"

        t_cands, next_ctx = extract_single_table_grid(
            text_grid=text_grid,
            raw_grid=raw_grid,
            cell_grid=cell_grid,
            table_index=table_item.table_index,
            source_type=source_type,
            is_textbox=table_item.is_textbox,
            is_nested=table_item.is_nested,
            metadata_fields=metadata_fields,
            raw_metadata_entries=raw_metadata_entries,
            global_warnings=global_warnings,
            antibiotic_panels_out=antibiotic_panels_out,
            narrative_findings_out=narrative_findings_out,
            prev_table_ctx=prev_table_ctx,
            active_section=active_section,
        )
        candidates_out.extend(t_cands)

    for nested_tbl in nested_by_parent.get(table_item.table_index, []):
        nested_grid, nested_raw, nested_cells = build_aligned_table_grid(nested_tbl.rows)
        if nested_grid:
            nested_src: ParameterSourceType = "textbox" if nested_tbl.is_textbox else "nested_table"
            n_cands, _ = extract_single_table_grid(
                text_grid=nested_grid,
                raw_grid=nested_raw,
                cell_grid=nested_cells,
                table_index=nested_tbl.table_index,
                source_type=nested_src,
                is_textbox=nested_tbl.is_textbox,
                is_nested=True,
                metadata_fields=metadata_fields,
                raw_metadata_entries=raw_metadata_entries,
                global_warnings=global_warnings,
                antibiotic_panels_out=antibiotic_panels_out,
                narrative_findings_out=narrative_findings_out,
                prev_table_ctx=None,
                active_section=active_section,
            )
            candidates_out.extend(n_cands)
        # Recurse in case of 2-level nested tables
        for deeper in nested_by_parent.get(nested_tbl.table_index, []):
            _process_table_and_nested(
                deeper,
                nested_by_parent,
                metadata_fields,
                raw_metadata_entries,
                global_warnings,
                antibiotic_panels_out,
                narrative_findings_out,
                candidates_out,
                None,
                active_section,
            )

    return next_ctx


def extract_all_layouts(
    doc_data: ExtractedDocxData,
) -> LayoutExtractionOutput:
    """
    Process ordered document blocks (paragraphs, tables, nested tables, textboxes) in exact reading order.

    Contiguous paragraph runs preserve multi-line reconstruction across lines, section headings propagate
    context into subsequent tables, and intervening sections cleanly delimit multi-page table continuations.
    """
    metadata_fields: dict[str, str] = {}
    raw_metadata_entries: list[str] = []
    global_warnings: list[str] = []
    narrative_findings: list[NarrativeFinding] = []
    antibiotic_panels: list[AntibioticSensitivityPanel] = []
    table_candidates: list[CandidateRecord] = []
    paragraph_candidates: list[CandidateRecord] = []

    _extract_metadata_from_headers_footers(
        doc_data.headers_footers, metadata_fields, raw_metadata_entries
    )

    nested_by_parent: dict[int, list[ExtractedTableItem]] = {}
    seen_table_indices: set[int] = set()
    for tbl in doc_data.tables:
        if tbl.is_nested and tbl.parent_table_index is not None:
            nested_by_parent.setdefault(tbl.parent_table_index, []).append(tbl)
            seen_table_indices.add(tbl.table_index)

    ctx_state = ParagraphContextState()
    prev_table_ctx: dict | None = None
    para_buffer: list[ExtractedParagraphItem] = []

    def _flush_paragraphs() -> None:
        nonlocal prev_table_ctx, para_buffer
        if not para_buffer:
            return
        p_cands, saw_break = extract_from_paragraph_stream(
            paragraphs=para_buffer,
            metadata_fields=metadata_fields,
            raw_metadata_entries=raw_metadata_entries,
            global_warnings=global_warnings,
            narrative_findings_out=narrative_findings,
            antibiotic_panels_out=antibiotic_panels,
            context_state=ctx_state,
        )
        paragraph_candidates.extend(p_cands)
        if saw_break:
            prev_table_ctx = None
        para_buffer = []

    for block in doc_data.ordered_blocks:
        if isinstance(block, ExtractedParagraphItem):
            para_buffer.append(block)
        elif isinstance(block, ExtractedTableItem):
            _flush_paragraphs()
            seen_table_indices.add(block.table_index)
            prev_table_ctx = _process_table_and_nested(
                table_item=block,
                nested_by_parent=nested_by_parent,
                metadata_fields=metadata_fields,
                raw_metadata_entries=raw_metadata_entries,
                global_warnings=global_warnings,
                antibiotic_panels_out=antibiotic_panels,
                narrative_findings_out=narrative_findings,
                candidates_out=table_candidates,
                prev_table_ctx=prev_table_ctx,
                active_section=ctx_state.active_section,
            )
            if prev_table_ctx and prev_table_ctx.get("kind") == "antibiotic_sensitivity":
                ctx_state.in_susceptibility_section = True

    _flush_paragraphs()

    # Defensive pass for any top-level tables not present in ordered_blocks
    for tbl in doc_data.tables:
        if tbl.table_index not in seen_table_indices and not tbl.is_nested:
            seen_table_indices.add(tbl.table_index)
            prev_table_ctx = _process_table_and_nested(
                table_item=tbl,
                nested_by_parent=nested_by_parent,
                metadata_fields=metadata_fields,
                raw_metadata_entries=raw_metadata_entries,
                global_warnings=global_warnings,
                antibiotic_panels_out=antibiotic_panels,
                narrative_findings_out=narrative_findings,
                candidates_out=table_candidates,
                prev_table_ctx=prev_table_ctx,
                active_section=ctx_state.active_section,
            )

    # Link reported organism or sample type back onto extracted susceptibility panels,
    # preferring findings explicitly within a microbiology/culture section.
    micro_organism = next(
        (
            nf.text.rstrip(".").strip()
            for nf in narrative_findings
            if nf.label
            and "organism" in nf.label.lower()
            and nf.status == "reported"
            and nf.text
            and is_microbiology_section(nf.section)
        ),
        None,
    )
    reported_organism = micro_organism or next(
        (
            nf.text.rstrip(".").strip()
            for nf in narrative_findings
            if nf.label and "organism" in nf.label.lower() and nf.status == "reported" and nf.text
        ),
        None,
    )
    micro_sample = next(
        (
            nf.text.rstrip(".").strip()
            for nf in narrative_findings
            if nf.label
            and ("sample type" in nf.label.lower() or "specimen" in nf.label.lower())
            and nf.status == "reported"
            and nf.text
            and is_microbiology_section(nf.section)
        ),
        None,
    )
    reported_sample = (
        micro_sample
        or next(
            (
                nf.text.rstrip(".").strip()
                for nf in narrative_findings
                if nf.label
                and ("sample type" in nf.label.lower() or "specimen" in nf.label.lower())
                and nf.status == "reported"
                and nf.text
            ),
            metadata_fields.get("specimen"),
        )
    )
    for panel in antibiotic_panels:
        if reported_organism and panel.organism is None:
            panel.organism = reported_organism
        if reported_sample and panel.sample_type is None:
            panel.sample_type = reported_sample

    return LayoutExtractionOutput(
        candidates=table_candidates + paragraph_candidates,
        narrative_findings=narrative_findings,
        antibiotic_panels=antibiotic_panels,
        metadata_fields=metadata_fields,
        raw_metadata_entries=raw_metadata_entries,
        global_warnings=global_warnings,
    )
