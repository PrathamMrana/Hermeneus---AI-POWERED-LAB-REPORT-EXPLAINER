"""Orchestrates layout-aware parameter extraction, metadata separation, and validation."""

from dataclasses import dataclass
import logging
from app.schemas.report import (
    AntibioticSensitivityPanel,
    DocumentStructureInfo,
    NarrativeFinding,
    ParameterRecord,
    ReportMetadata,
    ReportType,
)
from app.services.docx_extractor import ExtractedDocxData
from app.services.extraction_validator import validate_and_finalize_records
from app.services.layout_extractors import extract_all_layouts
from app.services.text_normalizer import normalize_document_text

logger = logging.getLogger("hermeneus.extraction")


@dataclass(slots=True)
class ParsedReportResult:
    report_type: ReportType
    normalized_text: str
    document_structure: DocumentStructureInfo
    metadata: ReportMetadata
    parameters: list[ParameterRecord]
    narrative_findings: list[NarrativeFinding]
    antibiotic_sensitivity_panels: list[AntibioticSensitivityPanel]
    complete_count: int
    partial_count: int
    ambiguous_count: int
    failed_count: int
    warnings: list[str]
    unsupported_content_warnings: list[str]


def _classify_report_type(
    parameters: list[ParameterRecord],
    narrative_findings: list[NarrativeFinding],
    antibiotic_panels: list[AntibioticSensitivityPanel],
) -> ReportType:
    has_params = bool(parameters)
    has_panels = bool(antibiotic_panels)
    has_narrative = bool(narrative_findings)

    if has_panels:
        return "mixed_report" if has_params else "microbiology_culture_sensitivity"
    if has_params and has_narrative:
        return "mixed_report"
    if has_params:
        return "laboratory_parameters"
    if has_narrative:
        is_micro = any(
            nf.section and "microbiology" in nf.section.lower()
            or (nf.label and ("culture" in nf.label.lower() or "organism" in nf.label.lower() or "colony" in nf.label.lower()))
            for nf in narrative_findings
        )
        return "microbiology_culture_sensitivity" if is_micro else "narrative_report"
    return "unstructured_or_empty"


def _apply_narrative_evidence_classification(
    narrative_findings: list[NarrativeFinding],
    parameters: list[ParameterRecord],
    antibiotic_panels: list[AntibioticSensitivityPanel],
    metadata_fields: dict[str, str],
) -> int:
    """
    Distinguish confirmed patient findings from unconfirmed pre-printed template boilerplate.

    When clinical/specimen/panel slots are blank or placeholders and no patient-specific clinical
    values were entered in the document, unattributed protocol/sterility phrases cannot be treated
    as confirmed results and are reclassified as 'uncertain_boilerplate'.
    """
    has_populated_measurements = any(p.value is not None for p in parameters) or any(
        panel.reported_count > 0 for panel in antibiotic_panels
    )
    has_populated_clinical_fields = any(
        nf.status == "reported"
        and nf.label is not None
        and nf.label not in {"Clinical Finding", "Section / Study Heading", "Instruction / Protocol Text"}
        for nf in narrative_findings
    )
    has_blank_template_slots = any(
        nf.status in {"missing_value", "template_placeholder"} for nf in narrative_findings
    ) or any(
        panel.total_count > 0 and panel.missing_count == panel.total_count
        for panel in antibiotic_panels
    )
    has_informative_metadata = any(
        bool(v and v.strip())
        for k, v in metadata_fields.items()
        if k not in {"disclaimer", "administrative_note", "page", "note"}
    )

    uncertain_count = 0
    lacks_clinical_confirmation = (
        not has_populated_measurements
        and not has_populated_clinical_fields
        and has_blank_template_slots
    )
    lacks_any_confirmation = (
        not has_populated_measurements
        and not has_populated_clinical_fields
        and not has_informative_metadata
    )

    for nf in narrative_findings:
        if nf.status == "uncertain_boilerplate":
            uncertain_count += 1
        elif nf.status == "reported" and nf.label == "Clinical Finding":
            if lacks_clinical_confirmation or lacks_any_confirmation:
                nf.status = "uncertain_boilerplate"
                nf.label = "Unconfirmed / Template Text"
                nf.evidence_note = (
                    "Preserved verbatim; cannot confirm as a patient-specific clinical finding because "
                    "specimen, organism, or measurement fields in this report are blank or placeholders."
                )
                uncertain_count += 1

    return uncertain_count


def parse_extracted_report(doc_data: ExtractedDocxData) -> ParsedReportResult:
    """Run full normalization, multi-layout extraction, metadata separation, and validation."""
    layout_out = extract_all_layouts(doc_data)
    has_structured_sections = bool(
        layout_out.narrative_findings or layout_out.antibiotic_panels
    )

    validation = validate_and_finalize_records(
        candidates=layout_out.candidates,
        metadata_fields=layout_out.metadata_fields,
        raw_metadata_entries=layout_out.raw_metadata_entries,
        global_warnings=layout_out.global_warnings,
        extracted_text=doc_data.extracted_text,
        has_structured_sections=has_structured_sections,
    )

    uncertain_boilerplate_count = _apply_narrative_evidence_classification(
        narrative_findings=layout_out.narrative_findings,
        parameters=validation.records,
        antibiotic_panels=layout_out.antibiotic_panels,
        metadata_fields=layout_out.metadata_fields,
    )

    warnings = list(validation.warnings)
    for panel in layout_out.antibiotic_panels:
        if panel.missing_count > 0:
            warnings.append(
                f"Antibiotic sensitivity panel '{panel.panel_name}' contains {panel.missing_count} of {panel.total_count} entry/entries with blank sensitivity results in the report."
            )

    blank_narrative_count = sum(
        1
        for nf in layout_out.narrative_findings
        if nf.status in {"missing_value", "template_placeholder"}
    )
    if blank_narrative_count > 0:
        warnings.append(
            f"{blank_narrative_count} narrative or culture field(s) contain blank entries or template placeholders in the report."
        )
    if uncertain_boilerplate_count > 0:
        warnings.append(
            f"{uncertain_boilerplate_count} narrative statement(s) may reflect pre-printed template boilerplate or instructions rather than confirmed patient results."
        )

    report_type = _classify_report_type(
        validation.records,
        layout_out.narrative_findings,
        layout_out.antibiotic_panels,
    )

    header_count = sum(1 for hf in doc_data.headers_footers if hf.kind == "header")
    footer_count = sum(1 for hf in doc_data.headers_footers if hf.kind == "footer")

    structure_info = DocumentStructureInfo(
        section_count=doc_data.section_count,
        paragraph_count=len(doc_data.paragraphs),
        table_count=len(doc_data.tables),
        nested_table_count=doc_data.nested_table_count,
        header_count=header_count,
        footer_count=footer_count,
        has_text_boxes=doc_data.has_text_boxes,
        text_box_count=doc_data.text_box_count,
        has_embedded_objects=doc_data.has_embedded_objects,
        has_images=doc_data.has_images,
    )

    logger.info(
        "Parsed report: type=%s params=%d (complete=%d partial=%d ambiguous=%d failed=%d) narrative=%d panels=%d metadata=%d",
        report_type,
        len(validation.records),
        validation.complete_count,
        validation.partial_count,
        validation.ambiguous_count,
        validation.failed_count,
        len(layout_out.narrative_findings),
        len(layout_out.antibiotic_panels),
        len(layout_out.metadata_fields),
    )

    return ParsedReportResult(
        report_type=report_type,
        normalized_text=normalize_document_text(doc_data.extracted_text),
        document_structure=structure_info,
        metadata=ReportMetadata(
            fields=layout_out.metadata_fields,
            raw_entries=layout_out.raw_metadata_entries,
        ),
        parameters=validation.records,
        narrative_findings=layout_out.narrative_findings,
        antibiotic_sensitivity_panels=layout_out.antibiotic_panels,
        complete_count=validation.complete_count,
        partial_count=validation.partial_count,
        ambiguous_count=validation.ambiguous_count,
        failed_count=validation.failed_count,
        warnings=warnings,
        unsupported_content_warnings=doc_data.unsupported_content_warnings,
    )
