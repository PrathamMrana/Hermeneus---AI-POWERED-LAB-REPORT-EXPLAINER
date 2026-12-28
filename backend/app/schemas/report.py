"""Pydantic models for health checks, document structure, metadata, and extracted records."""

from typing import Literal
from pydantic import BaseModel, Field

ExtractionStatus = Literal[
    "complete",
    "partial",
    "ambiguous",
    "failed",
]
ExtractionConfidence = Literal["high", "medium", "low"]
ParameterSourceType = Literal[
    "table",
    "nested_table",
    "paragraph",
    "multiline_paragraph",
    "sentence",
    "textbox",
]


class FieldConfidence(BaseModel):
    parameter: ExtractionConfidence = "high"
    value: ExtractionConfidence | None = None
    unit: ExtractionConfidence | None = None
    reference_range: ExtractionConfidence | None = None
    result_flag: ExtractionConfidence | None = None


ReportType = Literal[
    "laboratory_parameters",
    "microbiology_culture_sensitivity",
    "narrative_report",
    "mixed_report",
    "unstructured_or_empty",
]
NarrativeFindingStatus = Literal[
    "reported",
    "uncertain_boilerplate",
    "template_heading",
    "missing_value",
    "template_placeholder",
]
class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    service: str = Field(..., examples=["hermeneus-backend"])
    version: str = Field(..., examples=["0.2.0"])


class SourceLocation(BaseModel):
    source_type: ParameterSourceType
    section_index: int | None = None
    paragraph_index: int | None = None
    table_index: int | None = None
    row_index: int | None = None
    cell_indices: list[int] = Field(default_factory=list)
    location_label: str


class NarrativeFinding(BaseModel):
    label: str | None = None
    text: str | None = None
    section: str | None = None
    status: NarrativeFindingStatus = "reported"
    evidence_note: str | None = None
    source_location: SourceLocation | None = None
    raw_text: str


class AntibioticSensitivityEntry(BaseModel):
    serial_number: str | None = None
    antibiotic: str
    sensitivity: str | None = None
    mic: str | None = None
    method: str | None = None
    source_location: SourceLocation | None = None
    extraction_status: ExtractionStatus = "partial"
    confidence: ExtractionConfidence = "high"
    raw_text: str


class AntibioticSensitivityPanel(BaseModel):
    panel_name: str = "Antibiotic Sensitivity"
    organism: str | None = None
    sample_type: str | None = None
    entries: list[AntibioticSensitivityEntry] = Field(default_factory=list)
    total_count: int = 0
    reported_count: int = 0
    missing_count: int = 0


class ParameterRecord(BaseModel):
    parameter: str
    normalized_parameter: str | None = None
    value: str | None = None
    unit: str | None = None
    reference_range: str | None = None
    result_flag: str | None = None
    remarks: str | None = None
    section_context: str | None = None
    specimen_context: str | None = None
    source_type: ParameterSourceType = "table"
    source_location: SourceLocation | None = None
    extraction_status: ExtractionStatus = "complete"
    confidence: ExtractionConfidence = "high"
    field_confidence: FieldConfidence = Field(default_factory=FieldConfidence)
    validation_warnings: list[str] = Field(default_factory=list)
    raw_text: str | None = None


class ReportMetadata(BaseModel):
    fields: dict[str, str] = Field(default_factory=dict)
    raw_entries: list[str] = Field(default_factory=list)


class DocumentStructureInfo(BaseModel):
    source_format: str = "docx"
    page_count: int | None = None
    scanned_page_numbers: list[int] = Field(default_factory=list)
    section_count: int = 0
    paragraph_count: int = 0
    table_count: int = 0
    nested_table_count: int = 0
    header_count: int = 0
    footer_count: int = 0
    has_text_boxes: bool = False
    text_box_count: int = 0
    has_embedded_objects: bool = False
    has_images: bool = False


class ReportExtractionResponse(BaseModel):
    success: bool
    report_id: str | None = None
    created_at: str | None = None
    filename: str
    file_size_bytes: int | None = None
    source_format: str = "docx"
    report_type: ReportType = "laboratory_parameters"
    extracted_text: str
    normalized_text: str = ""
    document_structure: DocumentStructureInfo = Field(
        default_factory=DocumentStructureInfo
    )
    metadata: ReportMetadata = Field(default_factory=ReportMetadata)
    parameters: list[ParameterRecord] = Field(default_factory=list)
    narrative_findings: list[NarrativeFinding] = Field(default_factory=list)
    antibiotic_sensitivity_panels: list[AntibioticSensitivityPanel] = Field(
        default_factory=list
    )
    parameter_count: int = 0
    complete_count: int = 0
    partial_count: int = 0
    ambiguous_count: int = 0
    failed_count: int = 0
    warnings: list[str] = Field(default_factory=list)
    unsupported_content_warnings: list[str] = Field(default_factory=list)
