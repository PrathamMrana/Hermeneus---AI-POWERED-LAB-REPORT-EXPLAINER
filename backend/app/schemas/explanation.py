"""Strict Pydantic schemas for AI-generated laboratory parameter explanations and provider telemetry."""

from typing import Literal
from pydantic import BaseModel, Field

ExplanationStatus = Literal[
    "within_range",
    "below_range",
    "above_range",
    "flagged",
    "qualitative_reported",
    "missing_value",
    "range_unavailable",
    "uncertain",
]

ExplanationScope = Literal["full", "single_parameter"]
ExplanationLanguage = Literal["en", "hi", "gu"]


class CalculationBreakdown(BaseModel):
    compared_boundary: str = "unavailable"
    limit_value: str | None = None
    observed_value: str | None = None
    difference: str | None = None
    absolute_difference: str | None = None
    percentage_deviation: float | None = None
    percentage_deviation_label: str | None = None
    boundary_margin: str | None = None
    boundary_margin_label: str | None = None
    formula: str | None = None
    unit: str | None = None
    step_by_step: list[str] = Field(default_factory=list)


class RangeIndicator(BaseModel):
    kind: Literal[
        "two_sided",
        "upper_bound",
        "lower_bound",
        "observed_interval",
        "unavailable",
    ] = "unavailable"
    lower_limit: float | None = None
    upper_limit: float | None = None
    observed_numeric: float | None = None
    marker_position_pct: float | None = None
    zone: Literal["below", "within", "above", "unavailable"] = "unavailable"
    distance_label: str = ""


class EvidenceItem(BaseModel):
    label: str
    value: str
    source: str


class RelatedParameterSummary(BaseModel):
    parameter: str
    value: str | None = None
    unit: str | None = None
    reference_range: str | None = None
    result_flag: str | None = None
    extraction_status: str = "complete"
    group: str = ""


class ReasoningTrace(BaseModel):
    input_evidence: list[str] = Field(default_factory=list)
    applied_rule: str = ""
    mathematical_calculation: str = ""
    classification_outcome: str = ""
    supporting_evidence: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class MedicalEvidenceSource(BaseModel):
    title: str
    url: str
    publication_or_update: str | None = None
    section: str | None = None
    population_context: str | None = None
    evidence_strength: Literal["established", "guideline", "general_information", "limited"] = "general_information"


class DeterministicParameterXAI(BaseModel):
    parameter: str
    classification: ExplanationStatus
    completeness_status: str
    confidence: str
    source_location: str | None = None
    source_flag: str | None = None
    flag_source_type: Literal["source_flag", "calculated", "conflict"] | None = None
    flag_conflict: bool = False
    why_classified_summary: str
    calculation: CalculationBreakdown
    range_indicator: RangeIndicator
    evidence: list[EvidenceItem] = Field(default_factory=list)
    medical_education_sources: list[MedicalEvidenceSource] = Field(default_factory=list)
    related_parameters: list[RelatedParameterSummary] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    what_this_does_not_tell_us: str
    reasoning_trace: ReasoningTrace


class OverviewFindingReason(BaseModel):
    parameter: str
    observed: str
    reference_range: str | None = None
    source_flag: str | None = None
    classification: ExplanationStatus
    why_highlighted: str


class ParameterGroupSummary(BaseModel):
    group_name: str
    count: int
    parameters: list[str] = Field(default_factory=list)


class DeterministicReportOverviewXAI(BaseModel):
    total_parameters: int = 0
    complete_count: int = 0
    partial_count: int = 0
    ambiguous_count: int = 0
    failed_count: int = 0
    below_range_count: int = 0
    within_range_count: int = 0
    above_range_count: int = 0
    qualitative_count: int = 0
    missing_value_count: int = 0
    range_unavailable_count: int = 0
    flagged_other_count: int = 0
    uncertain_count: int = 0
    flag_conflict_count: int = 0
    microbiology_entry_count: int = 0
    source_flagged_items: list[OverviewFindingReason] = Field(default_factory=list)
    calculated_out_of_range_items: list[OverviewFindingReason] = Field(default_factory=list)
    missing_unit_parameters: list[str] = Field(default_factory=list)
    missing_range_parameters: list[str] = Field(default_factory=list)
    parameter_groups: list[ParameterGroupSummary] = Field(default_factory=list)
    what_report_contains: str = ""
    what_report_cannot_establish: list[str] = Field(default_factory=list)
    how_overview_was_generated: list[str] = Field(default_factory=list)


class MedicalAssociation(BaseModel):
    statement: str
    association_type: Literal["possible_cause", "symptom_association", "risk_association", "functional_effect"] = "risk_association"
    evidence_strength: Literal["established", "guideline", "general_information", "limited"] = "general_information"
    sources: list[MedicalEvidenceSource] = Field(default_factory=list)


class MedicalThreshold(BaseModel):
    label: str
    value: str
    unit: str | None = None
    threshold_type: Literal["reference_interval", "diagnostic_criterion", "screening_threshold", "severity_category", "risk_threshold", "treatment_target", "other"]
    population_context: str
    source_title: str
    source_url: str
    publication_or_update: str | None = None


class ParameterMedicalEducation(BaseModel):
    parameter_key: str = Field(default="", max_length=256)
    specimen_context: Literal["blood", "urine", "other", "unknown"] = "unknown"
    purpose: str
    why_tested: str
    lower_levels: str
    higher_levels: str
    possible_lower_associations: list[MedicalAssociation] = Field(default_factory=list)
    possible_higher_associations: list[MedicalAssociation] = Field(default_factory=list)
    associated_symptoms: list[MedicalAssociation] = Field(default_factory=list)
    influencing_factors: list[str] = Field(default_factory=list)
    thresholds: list[MedicalThreshold] = Field(default_factory=list)
    cannot_establish: str
    verification_status: Literal["verified", "partially_verified", "unavailable"] = "unavailable"
    sources: list[MedicalEvidenceSource] = Field(default_factory=list)


class MedicalEducationTranslation(BaseModel):
    purpose: str = Field(default="", max_length=800)
    why_tested: str = Field(default="", max_length=800)
    lower_levels: str = Field(default="", max_length=1200)
    higher_levels: str = Field(default="", max_length=1200)
    possible_lower_associations: list[str] = Field(default_factory=list, max_length=10)
    possible_higher_associations: list[str] = Field(default_factory=list, max_length=10)
    associated_symptoms: list[str] = Field(default_factory=list, max_length=10)
    influencing_factors: list[str] = Field(default_factory=list, max_length=10)
    threshold_contexts: list[str] = Field(default_factory=list, max_length=10)
    source_contexts: list[str] = Field(default_factory=list, max_length=10)
    cannot_establish: str = Field(default="", max_length=800)
    unit_explanation: str = Field(default="", max_length=600)
    related_context_summary: str = Field(default="", max_length=1200)


class ParameterExplanation(BaseModel):
    parameter: str = Field(..., min_length=1, max_length=256)
    result: str | None = Field(default=None, max_length=256)
    unit: str | None = Field(default=None, max_length=128)
    reference_range: str | None = Field(default=None, max_length=256)
    source_flag: str | None = Field(default=None, max_length=128)
    status: ExplanationStatus
    what_it_measures: str = Field(..., min_length=4, max_length=600)
    simple_explanation: str = Field(..., min_length=6, max_length=1000)
    educational_significance: str = Field(default="", max_length=1000)
    what_this_does_not_tell_us: str = Field(default="", max_length=800)
    additional_context_note: str = Field(default="", max_length=800)
    limitations: list[str] = Field(default_factory=list, max_length=10)
    lower_level_explanation: str = Field(default="", max_length=1200)
    higher_level_explanation: str = Field(default="", max_length=1200)
    personalized_summary: str = Field(default="", max_length=1200)
    unit_explanation: str = Field(default="", max_length=600)
    level_1_simple: str = Field(default="", max_length=1500)
    level_2_report: str = Field(default="", max_length=2000)
    level_3_scientific: str = Field(default="", max_length=2500)
    related_context_summary: str = Field(default="", max_length=1200)
    medical_education: ParameterMedicalEducation | None = None
    medical_education_translation: MedicalEducationTranslation | None = None
    xai: DeterministicParameterXAI | None = None


class StructuredExplanationOutput(BaseModel):
    summary: str = Field(..., min_length=6, max_length=1500)
    parameters: list[ParameterExplanation] = Field(default_factory=list)
    important_notes: list[str] = Field(default_factory=list, max_length=12)
    missing_information: list[str] = Field(default_factory=list, max_length=15)
    disclaimer: str = Field(..., min_length=10, max_length=500)


class ProviderHTTPRequestAttempt(BaseModel):
    attempt: int = Field(ge=1)
    outcome: Literal[
        "success",
        "auth_error",
        "rate_limit",
        "timeout",
        "network_error",
        "bad_request",
        "upstream_error",
        "malformed_response",
    ]
    error_category: str | None = None
    failure_reason: str | None = Field(default=None, max_length=64)
    provider_status_code: int | None = Field(default=None, ge=100, le=599)


class ProviderAttemptSummary(BaseModel):
    provider: str
    model: str
    outcome: Literal[
        "success",
        "skipped_unconfigured",
        "skipped_disabled",
        "skipped_cooldown",
        "auth_error",
        "rate_limit",
        "timeout",
        "network_error",
        "bad_request",
        "upstream_error",
        "malformed_response",
        "validation_rejected",
    ]
    error_category: str | None = None
    failure_reason: str | None = Field(default=None, max_length=64)
    provider_status_code: int | None = Field(default=None, ge=100, le=599)
    request_attempts: list[ProviderHTTPRequestAttempt] = Field(default_factory=list)
    latency_ms: int = 0


class ExplainReportRequest(BaseModel):
    parameter: str | None = Field(default=None, max_length=256)
    regenerate: bool = False
    language: ExplanationLanguage = "en"


class ReportExplanationResponse(BaseModel):
    report_id: str
    scope: ExplanationScope = "full"
    target_parameter: str | None = None
    explanation_version: str
    provider_used: str
    model_used: str
    fallback_occurred: bool
    is_deterministic_fallback: bool = False
    fallback_reason: str | None = None
    cached: bool = False
    cache_status: Literal["hit", "miss"] = "miss"
    generated_at: str
    total_duration_ms: int = 0
    attempt_trail: list[ProviderAttemptSummary] = Field(default_factory=list)
    report_overview_xai: DeterministicReportOverviewXAI | None = None
    explanation: StructuredExplanationOutput


class DeterministicReportXAIResponse(BaseModel):
    report_id: str
    generated_ms: int = 0
    report_overview_xai: DeterministicReportOverviewXAI
    parameters_xai: list[DeterministicParameterXAI] = Field(default_factory=list)
    cached_full_explanation: ReportExplanationResponse | None = None
    cached_parameter_explanations: dict[str, ReportExplanationResponse] = Field(
        default_factory=dict
    )


class ProviderOperationalStatus(BaseModel):
    provider: str
    priority_rank: int
    configured: bool
    enabled: bool
    model: str
    circuit_state: Literal["closed", "open_cooldown"]
    cooldown_remaining_seconds: int = 0
    total_requests: int = 0
    success_count: int = 0
    failure_count: int = 0
    validation_rejection_count: int = 0
    consecutive_failures: int = 0
    last_latency_ms: int | None = None
    avg_latency_ms: float | None = None
    last_error_category: str | None = None
    last_error_at: str | None = None


class ExplanationTelemetrySummary(BaseModel):
    total_requests: int = 0
    cache_hits: int = 0
    cache_hit_rate: float = 0.0
    fallback_count: int = 0
    fallback_frequency: float = 0.0
    validation_rejection_rate: float = 0.0


class ProvidersStatusResponse(BaseModel):
    ai_explanations_enabled: bool
    priority_order: list[str]
    telemetry: ExplanationTelemetrySummary = Field(
        default_factory=ExplanationTelemetrySummary
    )
    providers: list[ProviderOperationalStatus]
