"""Pydantic schemas for Health Timeline, report selection, and longitudinal parameter comparison."""

from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.explanation import ExplanationLanguage

DateStatus = Literal["verified", "ambiguous", "missing"]
ChangeDirection = Literal["increased", "decreased", "unchanged"]
ComparisonOutcome = Literal["comparable", "not_comparable"]
NotComparableReason = Literal[
    "incompatible_units",
    "missing_unit",
    "specimen_mismatch",
    "methodology_mismatch",
    "qualitative_result",
    "missing_value",
    "invalid_numeric_value",
    "ambiguous_extraction",
    "single_observation_only",
    "duplicate_within_report",
    "missing_report_date",
]


class TimelineReportMetadataItem(BaseModel):
    report_id: str
    filename: str
    report_type: str
    processing_status: str
    parameter_count: int
    complete_count: int
    partial_count: int
    report_date_iso: str | None = None
    report_date_display: str | None = None
    report_date_raw: str | None = None
    report_date_source: str | None = None
    date_status: DateStatus = "missing"
    date_note: str | None = None
    specimen: str | None = None
    uploaded_at: str


class TimelineReportsListResponse(BaseModel):
    reports: list[TimelineReportMetadataItem] = Field(default_factory=list)
    total: int = 0
    verified_date_count: int = 0
    missing_or_ambiguous_date_count: int = 0


class TimelineCompareRequest(BaseModel):
    report_ids: list[str] = Field(..., min_length=2, max_length=20)
    language: ExplanationLanguage = "en"


class TimelineObservationPoint(BaseModel):
    report_id: str
    filename: str
    report_date_iso: str | None = None
    report_date_display: str | None = None
    date_status: DateStatus = "missing"
    uploaded_at: str
    original_parameter_name: str
    raw_value: str | None = None
    numeric_value: float | None = None
    unit: str | None = None
    canonical_unit: str | None = None
    reference_range: str | None = None
    reference_lower: float | None = None
    reference_upper: float | None = None
    reference_kind: str = "unavailable"
    abnormal_flag: str | None = None
    classification: str = "uncertain"
    extraction_status: str = "complete"
    methodology: str | None = None
    specimen_context: str = "unknown"
    is_numeric: bool = False
    is_plottable: bool = False
    missing_in_report: bool = False


class VerifiedReferenceBand(BaseModel):
    lower: float | None = None
    upper: float | None = None
    kind: Literal["two_sided", "upper_bound", "lower_bound"]
    reference_range_text: str
    unit: str | None = None


class ComparableParameterComparison(BaseModel):
    comparison_id: str
    canonical_key: str
    parameter_name: str
    unit: str | None = None
    specimen_context: str = "unknown"
    panel_group: str | None = None
    previous_report_id: str
    previous_filename: str
    previous_date_display: str | None = None
    previous_date_status: DateStatus = "missing"
    previous_value: str
    previous_numeric: float
    previous_reference_range: str | None = None
    previous_flag: str | None = None
    previous_classification: str
    latest_report_id: str
    latest_filename: str
    latest_date_display: str | None = None
    latest_date_status: DateStatus = "missing"
    latest_value: str
    latest_numeric: float
    latest_reference_range: str | None = None
    latest_flag: str | None = None
    latest_classification: str
    absolute_change: float
    absolute_change_display: str
    percent_change: float | None = None
    percent_change_display: str | None = None
    percent_change_unavailable_reason: str | None = None
    direction: ChangeDirection
    reference_intervals_compatible: bool = False
    verified_reference_band: VerifiedReferenceBand | None = None
    observation_count: int
    plottable_count: int
    has_missing_dates: bool = False
    has_missing_reports: bool = False
    change_summary: str
    observations: list[TimelineObservationPoint] = Field(default_factory=list)


class NonComparableParameterItem(BaseModel):
    comparison_id: str
    canonical_key: str
    parameter_name: str
    reason_code: NotComparableReason
    reason_summary: str
    units_observed: list[str] = Field(default_factory=list)
    specimens_observed: list[str] = Field(default_factory=list)
    methodologies_observed: list[str] = Field(default_factory=list)
    observations: list[TimelineObservationPoint] = Field(default_factory=list)


class TimelineComparisonSummary(BaseModel):
    total_reports_selected: int = 0
    comparable_count: int = 0
    not_comparable_count: int = 0
    increased_count: int = 0
    decreased_count: int = 0
    unchanged_count: int = 0
    verified_date_report_count: int = 0
    missing_or_ambiguous_date_report_count: int = 0


class TimelineCompareResponse(BaseModel):
    reports: list[TimelineReportMetadataItem] = Field(default_factory=list)
    summary: TimelineComparisonSummary
    comparable_parameters: list[ComparableParameterComparison] = Field(default_factory=list)
    not_comparable_parameters: list[NonComparableParameterItem] = Field(default_factory=list)
    deterministic_overview: str
    disclaimer: str


class TimelineExplainRequest(BaseModel):
    report_ids: list[str] = Field(..., min_length=2, max_length=20)
    language: ExplanationLanguage = "en"


class TimelineExplainResponse(BaseModel):
    summary: str
    highlights: list[str] = Field(default_factory=list)
    provider_used: str
    model_used: str
    is_deterministic_fallback: bool = True
    disclaimer: str
