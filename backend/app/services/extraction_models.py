"""Internal domain dataclasses shared across document extraction, normalization, reconciliation, and validation."""

from dataclasses import dataclass, field
from app.schemas.report import (
    AntibioticSensitivityPanel,
    ExtractionConfidence,
    ExtractionStatus,
    FieldConfidence,
    NarrativeFinding,
    ParameterSourceType,
    SourceLocation,
)


@dataclass(slots=True)
class CandidateRecord:
    parameter: str
    normalized_parameter: str | None
    value: str | None
    unit: str | None
    reference_range: str | None
    source_type: ParameterSourceType
    source_location: SourceLocation
    raw_text: str
    result_flag: str | None = None
    remarks: str | None = None
    section_context: str | None = None
    missing_reason: str | None = None
    extraction_status: ExtractionStatus = "complete"
    confidence: ExtractionConfidence = "high"
    field_confidence: FieldConfidence = field(default_factory=FieldConfidence)
    validation_warnings: list[str] = field(default_factory=list)


@dataclass(slots=True)
class LayoutExtractionOutput:
    candidates: list[CandidateRecord]
    narrative_findings: list[NarrativeFinding]
    antibiotic_panels: list[AntibioticSensitivityPanel]
    metadata_fields: dict[str, str]
    raw_metadata_entries: list[str]
    global_warnings: list[str]
