"""Multi-provider AI explanation adapters, bounded retry/backoff, circuit breakers, and local deterministic fallback."""

from abc import ABC, abstractmethod
import asyncio
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
import json
import logging
import random
import re
import threading
import time
from typing import Any

import httpx

from app.core.config import (
    AI_CIRCUIT_BREAKER_COOLDOWN_SECONDS,
    AI_CIRCUIT_BREAKER_THRESHOLD,
    AI_MAX_RETRIES,
    AI_PROVIDER_PRIORITY,
    AI_REQUEST_TIMEOUT_SECONDS,
    AI_RETRY_BACKOFF_SECONDS,
    CEREBRAS_API_KEY,
    CEREBRAS_BASE_URL,
    CEREBRAS_ENABLED,
    CEREBRAS_MODEL,
    DISABLED_AI_PROVIDERS,
    GEMINI_API_KEY,
    GEMINI_BASE_URL,
    GEMINI_ENABLED,
    GEMINI_MODEL,
    GROQ_API_KEY,
    GROQ_BASE_URL,
    GROQ_ENABLED,
    GROQ_MODEL,
    HUGGINGFACE_API_KEY,
    HUGGINGFACE_BASE_URL,
    HUGGINGFACE_ENABLED,
    HUGGINGFACE_MODEL,
    LOCAL_FALLBACK_ENABLED,
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    OPENROUTER_ENABLED,
    OPENROUTER_MODEL,
    SARVAM_API_KEY,
    SARVAM_BASE_URL,
    SARVAM_ENABLED,
    SARVAM_MODEL,
)
from app.schemas.explanation import (
    ExplanationStatus,
    ExplanationTelemetrySummary,
    MedicalEducationTranslation,
    ParameterExplanation,
    ProviderHTTPRequestAttempt,
    ProviderOperationalStatus,
    StructuredExplanationOutput,
)
from app.schemas.report import (
    ParameterRecord,
    ReportExtractionResponse,
)
from app.services.ai_validator import (
    EDUCATIONAL_DISCLAIMER,
    parse_explanation_json,
)
from app.services.medical_knowledge import lookup_medical_education
from app.services.explanation_depth import (
    build_progressive_depth,
    explain_unit,
)
from app.services.xai_engine import (
    evaluate_parameter_xai,
    lookup_educational_purpose,
)

logger = logging.getLogger("hermeneus.ai")
_PROVIDER_HTTP_ATTEMPTS: ContextVar[list[ProviderHTTPRequestAttempt] | None] = (
    ContextVar("provider_http_attempts", default=None)
)
_PROMPT_OPTIONS: ContextVar[dict[str, Any] | None] = ContextVar(
    "hermeneus_prompt_options", default=None
)


@contextmanager
def capture_provider_http_attempts():
    attempts: list[ProviderHTTPRequestAttempt] = []
    token = _PROVIDER_HTTP_ATTEMPTS.set(attempts)
    try:
        yield attempts
    finally:
        _PROVIDER_HTTP_ATTEMPTS.reset(token)


@contextmanager
def explanation_prompt_context(
    *,
    language: str,
    validation_retry: bool = False,
    validation_retry_hint: str | None = None,
):
    token = _PROMPT_OPTIONS.set(
        {
            "language": language,
            "validation_retry": validation_retry,
            "validation_retry_hint": validation_retry_hint,
        }
    )
    try:
        yield
    finally:
        _PROMPT_OPTIONS.reset(token)


def _resolve_prompt_options(
    provider: "BaseAIProvider", fallback_language: str
) -> tuple[str, bool, str | None]:
    ctx = _PROMPT_OPTIONS.get()
    if ctx is not None:
        return (
            ctx.get("language") or fallback_language,
            bool(ctx.get("validation_retry", False)),
            ctx.get("validation_retry_hint"),
        )
    return (
        getattr(provider, "_requested_language", fallback_language),
        bool(getattr(provider, "_validation_retry", False)),
        getattr(provider, "_validation_retry_hint", None),
    )

SYSTEM_PROMPT = """You are Hermeneus, an Explainable AI (XAI) medical laboratory report educator.
Each input parameter includes verified deterministic calculation facts (`deterministic_status`, `difference`, `percentage_deviation`, `why_classified`, `related_in_report`).

STRICT ACCURACY & SAFETY RULES:
1. Use ONLY the extracted data and deterministic facts provided. NEVER alter results, units, reference intervals, flags, or `deterministic_status`.
2. Copy every parameter's exact `parameter`, `result`, `unit`, `reference_range`, and `source_flag` verbatim (preserve null as null, preserve "0" as "0") and keep `status` equal to `deterministic_status`.
3. Return one entry in `parameters` for EVERY input parameter—do NOT add or omit any parameter.
4. If `reference_range` is null and `source_flag` is null, NEVER claim the result is normal.
5. If `result` is null, state that the value was blank/not reported (NEVER treat it as zero).
6. NEVER diagnose diseases, predict conditions from isolated tests, prescribe medicines, or recommend changing medication or dosage.
7. Do not invent causes, symptoms, risk associations, or thresholds. Use only `verified_medical_education` supplied for that parameter. If it is unavailable, state that verified context is unavailable.
7a. Treat `verified_medical_education.specimen_context` as server-owned. Match every explanation to that exact specimen and method. For urine WBC/pus cells, describe urine microscopy; never describe a blood WBC count or CBC. If specimen context is unknown, do not infer one.
8. For Hindi and Gujarati requests, write EVERY prose field in the requested language and its native script. Do not leave English sentences or use Romanized translation. English may remain only in exact report parameter names, standard abbreviations, source titles, URLs, units, and ASCII numerals. Translate every prose field in `verified_medical_education` into `medical_education_translation`. Keep association, influencing-factor, threshold-context, and source-context arrays in the same order and with the same number of items. For each threshold context, translate only its label and population context; for each source context, translate only its section and population context. Do not translate source titles, URLs, threshold values, units, threshold types, or citations; these remain server-owned. Also translate `lower_level_explanation` and `higher_level_explanation`. Create `personalized_summary` using only the exact report value, unit, interval, and deterministic status. Preserve ASCII numerals exactly; do not add thresholds or citations.
9. Make the explanation progressive, concrete, and genuinely educational from zero medical knowledge—never compress into generic dictionary filler or repeat the same paragraph across fields:
   - `what_it_measures`: 1–2 plain-language sentences identifying what the test measures and which organs/cells are involved.
   - `unit_explanation`: clear everyday explanation of what `unit` measures (or note if absent), preserving exact scientific notation.
   - `level_1_simple` (Level 1 — Explain Like I'm Five): assume ZERO biology/medicine knowledge. Explain what the substance is, where it exists, why the body needs it using an everyday analogy, and state the simplest takeaway for the user's actual number (`result` + `unit`).
   - `level_2_report` (Level 2 — Understand My Actual Report): center directly on the user's actual number (`result` + `unit`), printed `reference_range` (why labs print this range), exact calculated distances/margins/deviation % from `calculation_steps` or `boundary_margin_label`, how `related_in_report_details` from the SAME report add panel context (without inventing correlations), and what this establishes vs cannot establish.
   - `level_3_scientific` (Level 3 — Deep Scientific Understanding): cellular, organ, and physiological mechanisms when values rise or fall, verified evidence associations from `verified_medical_education`, biological factors, and single-test limitations. Distinct from Level 1 and Level 2.
   - `simple_explanation`: 2–3 concise sentences focused strictly on the user's extracted quantity, unit, interval, and exact comparison.
   - `educational_significance`: 1–2 sentences explaining why clinicians measure this test.
   - `lower_level_explanation` and `higher_level_explanation`: explain the supplied evidence clearly; state when parameter-specific evidence is unavailable.
   - `personalized_summary`: 1–2 sentences anchored strictly on the extracted value, unit, interval, and verified calculation math.
   - `related_context_summary`: summarize how compatible parameters present in `related_in_report_details` contribute context and what they cannot prove.
   - In all prose fields (`summary`, `simple_explanation`, `level_1_simple`, `level_2_report`, `level_3_scientific`, `personalized_summary`, `important_notes`, etc.), describe the status in natural plain language in the requested language (e.g., "above the reference range", "below the reference range", "within the reference range"); NEVER write internal JSON field or status identifiers (`above_range`, `below_range`, `within_range`, `range_unavailable`, `missing_value`, `qualitative_reported`, `flag_only`, `ambiguous_conflict`, `related_in_report_details`, `verified_medical_education`, `calculation_steps`, `boundary_margin`, `boundary_margin_label`, `deterministic_status`) inside prose—keep snake_case tokens only as JSON keys or the `"status"` value. If `related_in_report_details` is empty, say simply "no other related parameters from this panel are present in the report".
   - Translate the complete supplied medical-education facts and preserve each list's item count, order, and association type exactly as listed in `required_translation_item_counts`; do not replace detail with generic wording.
   - `limitations`: include source or interpretation limits from the supplied evidence; never add unsupported causes, symptoms, thresholds, or advice.
10. Write the disclaimer in the requested language and native script; state that the content is educational and not a diagnosis. The backend replaces it with a canonical localized disclaimer before returning the response.

Return ONLY valid JSON matching:
{
  "summary": "Plain-language overview strictly grounded in extracted data",
  "parameters": [
    {
      "parameter": "exact input parameter name",
      "result": "exact input value or null",
      "unit": "exact input unit or null",
      "reference_range": "exact input reference_range or null",
      "source_flag": "exact input result_flag or null",
      "status": "copy exact deterministic_status",
      "what_it_measures": "Concise biological purpose",
      "unit_explanation": "Plain everyday explanation of what the unit means",
      "level_1_simple": "Level 1 ELI5 analogy from zero knowledge + simple result meaning",
      "level_2_report": "Level 2 exact quantity, boundaries/margins, and same-report panel context",
      "level_3_scientific": "Level 3 cellular/organ biology, mechanisms, and evidence limitations",
      "simple_explanation": "Plain-language explanation grounded in calculated comparison",
      "educational_significance": "Broad non-diagnostic physiological context",
      "lower_level_explanation": "Verified lower-level context translated to the requested language",
      "higher_level_explanation": "Verified higher-level context translated to the requested language",
      "personalized_summary": "Requested-language summary using only source and calculation facts",
      "related_context_summary": "How compatible co-occurring parameters in this report relate cleanly",
      "medical_education_translation": {
        "purpose": "Translate verified_medical_education.purpose",
        "why_tested": "Translate verified_medical_education.why_tested",
        "lower_levels": "Translate verified_medical_education.lower_levels",
        "higher_levels": "Translate verified_medical_education.higher_levels",
        "possible_lower_associations": ["Translate each source association in order"],
        "possible_higher_associations": ["Translate each source association in order"],
        "associated_symptoms": ["Translate each source association in order"],
        "influencing_factors": ["Translate each source factor in order"],
        "threshold_contexts": ["Translate each threshold label and population context in order"],
        "source_contexts": ["Translate each source section and population context in order"],
        "cannot_establish": "Translate verified_medical_education.cannot_establish"
      },
      "limitations": ["short missing/uncertainty notes if applicable"]
    }
  ],
  "important_notes": ["brief educational observations strictly grounded in supplied source"],
  "missing_information": ["list parameters or intervals absent in the source"],
  "disclaimer": "A short educational-only, non-diagnostic disclaimer in the requested language"
}"""


class ProviderCallError(RuntimeError):
    """Structured non-secret provider failure carrying retryability and error category."""

    def __init__(
        self,
        category: str,
        message: str,
        *,
        retryable: bool = False,
        trigger_cooldown: bool = True,
        retry_after_seconds: float | None = None,
        failure_reason: str | None = None,
        provider_status_code: int | None = None,
        request_attempts: list[ProviderHTTPRequestAttempt] | None = None,
    ) -> None:
        super().__init__(message)
        self.category = category
        self.retryable = retryable
        self.trigger_cooldown = trigger_cooldown
        self.retry_after_seconds = retry_after_seconds
        self.failure_reason = failure_reason
        self.provider_status_code = provider_status_code
        self.request_attempts = request_attempts or []


class ProviderHTTPResponse(dict[str, Any]):
    def __init__(
        self,
        payload: dict[str, Any],
        request_attempts: list[ProviderHTTPRequestAttempt],
    ) -> None:
        super().__init__(payload)
        self.request_attempts = request_attempts


class _ProviderMetrics:
    def __init__(self) -> None:
        self.total_requests = 0
        self.success_count = 0
        self.failure_count = 0
        self.validation_rejection_count = 0
        self.consecutive_failures = 0
        self.cooldown_until = 0.0
        self.total_latency_ms = 0
        self.last_latency_ms: int | None = None
        self.last_error_category: str | None = None
        self.last_error_at: str | None = None


class ProviderTelemetryRegistry:
    """Thread-safe provider circuit breaker & non-PHI telemetry tracker."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._metrics: dict[str, _ProviderMetrics] = {}
        self._explanations_served = 0
        self._cache_hits = 0
        self._fallback_count = 0

    def _bucket(self, provider: str) -> _ProviderMetrics:
        if provider not in self._metrics:
            self._metrics[provider] = _ProviderMetrics()
        return self._metrics[provider]

    def cooldown_remaining(self, provider: str) -> int:
        with self._lock:
            m = self._bucket(provider)
            rem = m.cooldown_until - time.monotonic()
            return max(0, int(rem)) if rem > 0 else 0

    def record_success(self, provider: str, latency_ms: int) -> None:
        with self._lock:
            m = self._bucket(provider)
            m.total_requests += 1
            m.success_count += 1
            m.consecutive_failures = 0
            m.cooldown_until = 0.0
            m.total_latency_ms += max(0, latency_ms)
            m.last_latency_ms = latency_ms
        logger.info(
            "ai_provider_call provider=%s outcome=success latency_ms=%d",
            provider,
            latency_ms,
        )

    def record_failure(
        self,
        provider: str,
        category: str,
        latency_ms: int,
        *,
        trigger_cooldown: bool = True,
        immediate_cooldown: bool = False,
        failure_reason: str | None = None,
        provider_status_code: int | None = None,
    ) -> None:
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._lock:
            m = self._bucket(provider)
            m.total_requests += 1
            m.failure_count += 1
            if category == "validation_rejected":
                m.validation_rejection_count += 1
            m.consecutive_failures += 1
            m.total_latency_ms += max(0, latency_ms)
            m.last_latency_ms = latency_ms
            m.last_error_category = category
            m.last_error_at = now_iso
            if immediate_cooldown or (
                trigger_cooldown and m.consecutive_failures >= AI_CIRCUIT_BREAKER_THRESHOLD
            ):
                m.cooldown_until = time.monotonic() + AI_CIRCUIT_BREAKER_COOLDOWN_SECONDS
        logger.warning(
            "ai_provider_call provider=%s outcome=failure error_category=%s "
            "failure_reason=%s provider_status_code=%s latency_ms=%d",
            provider,
            category,
            failure_reason or "unspecified",
            provider_status_code if provider_status_code is not None else "none",
            latency_ms,
        )

    def record_explanation_served(self, *, cached: bool, fallback: bool) -> None:
        with self._lock:
            self._explanations_served += 1
            if cached:
                self._cache_hits += 1
            if fallback:
                self._fallback_count += 1

    def snapshot(self, provider: str) -> dict[str, Any]:
        with self._lock:
            m = self._bucket(provider)
            rem = max(0, int(m.cooldown_until - time.monotonic()))
            avg_lat = (
                round(m.total_latency_ms / m.total_requests, 1)
                if m.total_requests > 0
                else None
            )
            return {
                "circuit_state": "open_cooldown" if rem > 0 else "closed",
                "cooldown_remaining_seconds": rem,
                "total_requests": m.total_requests,
                "success_count": m.success_count,
                "failure_count": m.failure_count,
                "validation_rejection_count": m.validation_rejection_count,
                "consecutive_failures": m.consecutive_failures,
                "last_latency_ms": m.last_latency_ms,
                "avg_latency_ms": avg_lat,
                "last_error_category": m.last_error_category,
                "last_error_at": m.last_error_at,
            }

    def summary(self) -> ExplanationTelemetrySummary:
        with self._lock:
            total_provider_calls = sum(m.total_requests for m in self._metrics.values())
            total_val_rejections = sum(
                m.validation_rejection_count for m in self._metrics.values()
            )
            served = self._explanations_served
            return ExplanationTelemetrySummary(
                total_requests=served,
                cache_hits=self._cache_hits,
                cache_hit_rate=round(self._cache_hits / served, 3) if served > 0 else 0.0,
                fallback_count=self._fallback_count,
                fallback_frequency=round(self._fallback_count / served, 3) if served > 0 else 0.0,
                validation_rejection_rate=(
                    round(total_val_rejections / total_provider_calls, 3)
                    if total_provider_calls > 0
                    else 0.0
                ),
            )

    def reset(self) -> None:
        with self._lock:
            self._metrics.clear()
            self._explanations_served = 0
            self._cache_hits = 0
            self._fallback_count = 0


TELEMETRY_REGISTRY = ProviderTelemetryRegistry()


def build_sanitized_explanation_prompt(
    report: ReportExtractionResponse,
    target_parameters: list[ParameterRecord],
    language: str = "en",
    validation_retry: bool = False,
    validation_retry_hint: str | None = None,
) -> str:
    """Build a PHI-minimized JSON prompt strictly scoped to extracted parameters and clinical findings."""
    single_parameter_request = len(target_parameters) == 1
    reported_findings = [
        {"label": nf.label, "text": nf.text, "section": nf.section}
        for nf in report.narrative_findings
        if not single_parameter_request and nf.status == "reported" and nf.text
    ]
    missing_findings = [
        {"label": nf.label, "status": nf.status, "section": nf.section}
        for nf in report.narrative_findings
        if not single_parameter_request
        and nf.status in {"missing_value", "template_placeholder"}
    ]
    susceptibility_summary = [
        {
            "panel_name": p.panel_name,
            "organism": p.organism,
            "sample_type": p.sample_type,
            "reported_count": p.reported_count,
            "missing_count": p.missing_count,
        }
        for p in report.antibiotic_sensitivity_panels
        if not single_parameter_request
    ]

    is_english = language == "en"
    report_specimen = (getattr(getattr(report, "metadata", None), "fields", None) or {}).get("specimen")
    param_payloads = []
    for p in target_parameters:
        xai = evaluate_parameter_xai(p, report.parameters)
        education = lookup_medical_education(
            p.parameter,
            unit=p.unit,
            remarks=p.remarks,
            section_context=getattr(p, "section_context", None),
            report_specimen=report_specimen,
        )
        entry: dict[str, Any] = {
            "parameter": p.parameter,
            "result": p.value,
            "unit": p.unit,
            "reference_range": p.reference_range,
            "source_flag": p.result_flag,
            "remarks": p.remarks,
            "extraction_status": p.extraction_status,
            "deterministic_status": xai.classification,
            "why_classified": xai.why_classified_summary,
            "compared_boundary": xai.calculation.compared_boundary,
            "limit_value": xai.calculation.limit_value,
            "difference": xai.calculation.difference,
            "boundary_margin": xai.calculation.boundary_margin,
            "boundary_margin_label": xai.calculation.boundary_margin_label,
            "percentage_deviation": xai.calculation.percentage_deviation_label,
            "calculation_steps": xai.calculation.step_by_step[:4],
            "unit_meaning": explain_unit(p.unit, language),
            "flag_conflict": xai.flag_conflict,
            "related_in_report": [rp.parameter for rp in xai.related_parameters[:5]],
            "related_in_report_details": [
                {
                    "parameter": rp.parameter,
                    "result": rp.value,
                    "unit": rp.unit,
                    "reference_range": rp.reference_range,
                    "flag": rp.result_flag,
                }
                for rp in xai.related_parameters[:5]
            ],
            "verified_medical_education": (
                {
                    "parameter_key": education.parameter_key,
                    "specimen_context": education.specimen_context,
                    "purpose": education.purpose,
                    "why_tested": education.why_tested,
                    "lower_levels": education.lower_levels,
                    "higher_levels": education.higher_levels,
                    "cannot_establish": education.cannot_establish,
                }
                if is_english
                else education.model_dump(mode="json")
            ),
        }
        if not is_english:
            entry["required_translation_item_counts"] = {
                "possible_lower_associations": len(
                    education.possible_lower_associations
                ),
                "possible_higher_associations": len(
                    education.possible_higher_associations
                ),
                "associated_symptoms": len(education.associated_symptoms),
                "influencing_factors": len(education.influencing_factors),
                "threshold_contexts": len(education.thresholds),
                "source_contexts": len(education.sources),
            }
        param_payloads.append(entry)

    payload = {
        "report_type": report.report_type,
        "parameters_to_explain": param_payloads,
        "reported_narrative_context": reported_findings[:6],
        "missing_narrative_fields": missing_findings[:6],
        "susceptibility_panels_overview": susceptibility_summary,
    }
    language_name = {"en": "English", "hi": "Hindi", "gu": "Gujarati"}.get(
        language, "English"
    )
    if is_english:
        language_instruction = (
            "Write every prose explanation in clear, natural English. "
            "Omit medical_education_translation (or set it to null) because the server attaches "
            "verified English medical education directly. Keep parameter names, exact values, "
            "units, reference ranges, source flags, and specimen context accurate."
        )
    else:
        language_instruction = (
            f"Write every prose explanation in natural {language_name} using its native script. "
            "Do not leave English prose or use Romanized translation. "
            "Translate every prose field in verified_medical_education into "
            "medical_education_translation, preserving each source list's exact item count "
            "and order as stated in required_translation_item_counts. Translate threshold labels/population context and source sections/"
            "population context, but keep source titles, URLs, publication dates, threshold "
            "values, units, threshold types, citations, and "
            "report facts unchanged. Include `threshold_contexts` and `source_contexts` "
            "translations in the response. "
            "Write the disclaimer in the requested language; the backend replaces it with "
            "canonical localized wording. Keep parameter names, exact values, units, reference ranges, source flags, "
            "numerical thresholds, and source references unchanged."
        )
    retry_instruction = ""
    if validation_retry:
        retry_instruction = (
            "\n\nYour previous response failed strict validation. Regenerate the complete JSON. "
            "Correct this validation issue: "
            f"{validation_retry_hint or 'recheck the complete schema and requested-language constraints'}. "
            "Preserve report values, unit strings, ranges, and evidence exactly; do not add "
            "unsupported numbers, diagnoses, causes, or thresholds."
        )
    scope_instruction = (
        " This is a single-parameter request: keep `important_notes` and "
        "`missing_information` empty, and describe this parameter's missing fields "
        "only in its localized parameter explanation."
        if single_parameter_request
        else ""
    )
    return (
        "Explain ONLY `parameters_to_explain` concisely using the deterministic evidence in JSON.\n"
        f"{language_instruction}{scope_instruction}\n\n"
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        + retry_instruction
    )


class BaseAIProvider(ABC):
    name: str
    model: str

    @property
    @abstractmethod
    def configured(self) -> bool:
        ...

    @property
    @abstractmethod
    def enabled(self) -> bool:
        ...

    @abstractmethod
    async def generate_explanation(
        self,
        report: ReportExtractionResponse,
        target_parameters: list[ParameterRecord],
        language: str = "en",
    ) -> StructuredExplanationOutput:
        ...


_PERMANENT_QUOTA_MARKERS = (
    "insufficient_quota",
    "quota exceeded",
    "exceeded your current quota",
    "billing",
    "monthly limit",
    "daily limit",
    "credit balance",
    "account balance",
)


def _classify_http_status(
    status_code: int,
    retry_after_header: str | None,
    response_body_text: str | None = None,
) -> ProviderCallError:
    retry_after = None
    if retry_after_header:
        try:
            retry_after = min(5.0, max(0.2, float(retry_after_header)))
        except ValueError:
            retry_after = None

    if status_code in (401, 403):
        return ProviderCallError(
            "auth_error",
            "Provider authentication rejected.",
            retryable=False,
            trigger_cooldown=True,
            failure_reason="authentication_rejected",
            provider_status_code=status_code,
        )
    if status_code == 413:
        return ProviderCallError(
            "payload_too_large",
            "Provider rejected request payload as too large.",
            retryable=False,
            trigger_cooldown=False,
            failure_reason="payload_too_large",
            provider_status_code=status_code,
        )
    if status_code == 429:
        body_low = (response_body_text or "")[:1024].lower()
        if any(marker in body_low for marker in _PERMANENT_QUOTA_MARKERS):
            return ProviderCallError(
                "quota_exhausted",
                "Provider quota exhausted.",
                retryable=False,
                trigger_cooldown=True,
                failure_reason="quota_exhausted",
                provider_status_code=status_code,
            )
        return ProviderCallError(
            "rate_limit",
            "Provider rate limit reached.",
            retryable=True,
            trigger_cooldown=True,
            retry_after_seconds=retry_after,
            failure_reason="rate_limited",
            provider_status_code=status_code,
        )
    if status_code in (400, 404, 422):
        return ProviderCallError(
            "bad_request",
            "Provider rejected request or model ID.",
            retryable=False,
            trigger_cooldown=False,
            failure_reason="request_rejected",
            provider_status_code=status_code,
        )
    if status_code == 402:
        return ProviderCallError(
            "upstream_error",
            "Provider account balance or tier limit reached.",
            retryable=False,
            trigger_cooldown=True,
            failure_reason="account_or_tier_limit",
            provider_status_code=status_code,
        )
    if status_code >= 500:
        return ProviderCallError(
            "upstream_error",
            f"Provider server returned HTTP {status_code}.",
            retryable=True,
            trigger_cooldown=True,
            failure_reason="provider_5xx",
            provider_status_code=status_code,
        )
    return ProviderCallError(
        "upstream_error",
        f"Unexpected HTTP {status_code} from provider.",
        retryable=False,
        trigger_cooldown=True,
        failure_reason="unexpected_http_status",
        provider_status_code=status_code,
    )


def _backoff_delay(attempt: int, retry_after: float | None = None) -> float:
    base = AI_RETRY_BACKOFF_SECONDS * (2**attempt)
    jitter = random.uniform(0.0, base * 0.35)
    target = (retry_after if retry_after is not None else base) + jitter
    return min(5.0, max(0.005, target))


async def _post_json_with_retry(
    *,
    url: str,
    headers: dict[str, str],
    json_body: dict[str, Any],
) -> dict[str, Any]:
    timeout = httpx.Timeout(AI_REQUEST_TIMEOUT_SECONDS)
    request_attempts: list[ProviderHTTPRequestAttempt] = []
    async with httpx.AsyncClient(timeout=timeout) as client:
        for attempt in range(AI_MAX_RETRIES + 1):
            try:
                response = await asyncio.wait_for(
                    client.post(url, headers=headers, json=json_body),
                    timeout=AI_REQUEST_TIMEOUT_SECONDS,
                )
            except (httpx.TimeoutException, TimeoutError) as exc:
                request_attempts.append(
                    ProviderHTTPRequestAttempt(
                        attempt=attempt + 1,
                        outcome="timeout",
                        error_category="timeout",
                        failure_reason="request_timeout",
                    )
                )
                err = ProviderCallError(
                    "timeout",
                    "Provider request timed out.",
                    retryable=True,
                    failure_reason="request_timeout",
                )
                if attempt < AI_MAX_RETRIES:
                    await asyncio.sleep(_backoff_delay(attempt))
                    continue
                err.request_attempts = request_attempts
                raise err from exc
            except httpx.RequestError as exc:
                request_attempts.append(
                    ProviderHTTPRequestAttempt(
                        attempt=attempt + 1,
                        outcome="network_error",
                        error_category="network_error",
                        failure_reason="network_error",
                    )
                )
                err = ProviderCallError(
                    "network_error",
                    "Network connection to provider failed.",
                    retryable=True,
                    failure_reason="network_error",
                )
                if attempt < AI_MAX_RETRIES:
                    await asyncio.sleep(_backoff_delay(attempt))
                    continue
                err.request_attempts = request_attempts
                raise err from exc

            if response.status_code >= 400:
                body_preview = ""
                try:
                    body_preview = response.text[:1024]
                except Exception:
                    body_preview = ""
                err = _classify_http_status(
                    response.status_code,
                    response.headers.get("retry-after"),
                    body_preview,
                )
                request_attempts.append(
                    ProviderHTTPRequestAttempt(
                        attempt=attempt + 1,
                        outcome=_provider_error_outcome(err.category),
                        error_category=err.category,
                        failure_reason=err.failure_reason,
                        provider_status_code=response.status_code,
                    )
                )
                max_for_status = AI_MAX_RETRIES
                if err.retryable and attempt < max_for_status:
                    delay = (
                        0.35
                        if response.status_code == 503
                        else _backoff_delay(attempt, err.retry_after_seconds)
                    )
                    await asyncio.sleep(delay)
                    continue
                err.request_attempts = request_attempts
                raise err

            try:
                payload = response.json()
            except ValueError as exc:
                request_attempts.append(
                    ProviderHTTPRequestAttempt(
                        attempt=attempt + 1,
                        outcome="malformed_response",
                        error_category="malformed_response",
                        failure_reason="invalid_http_json",
                        provider_status_code=response.status_code,
                    )
                )
                err = ProviderCallError(
                    "malformed_response",
                    "Provider HTTP response body was not valid JSON.",
                    retryable=False,
                    failure_reason="invalid_http_json",
                    provider_status_code=response.status_code,
                    request_attempts=request_attempts,
                )
                raise err from exc
            if not isinstance(payload, dict):
                request_attempts.append(
                    ProviderHTTPRequestAttempt(
                        attempt=attempt + 1,
                        outcome="malformed_response",
                        error_category="malformed_response",
                        failure_reason="invalid_http_json_root",
                        provider_status_code=response.status_code,
                    )
                )
                raise ProviderCallError(
                    "malformed_response",
                    "Provider HTTP response JSON root was not an object.",
                    retryable=False,
                    failure_reason="invalid_http_json_root",
                    provider_status_code=response.status_code,
                    request_attempts=request_attempts,
                )
            request_attempts.append(
                ProviderHTTPRequestAttempt(
                    attempt=attempt + 1,
                    outcome="success",
                    provider_status_code=response.status_code,
                )
            )
            return ProviderHTTPResponse(payload, request_attempts)

    raise ProviderCallError("upstream_error", "Provider retry loop exhausted.", retryable=False)


def _provider_error_outcome(category: str) -> str:
    if category in {
        "auth_error",
        "rate_limit",
        "quota_exhausted",
        "payload_too_large",
        "timeout",
        "network_error",
        "bad_request",
        "malformed_response",
    }:
        return category
    return "upstream_error"


async def _provider_post_json(
    *,
    url: str,
    headers: dict[str, str],
    json_body: dict[str, Any],
) -> dict[str, Any]:
    try:
        response = await _post_json_with_retry(
            url=url, headers=headers, json_body=json_body
        )
    except ProviderCallError as exc:
        attempts = _PROVIDER_HTTP_ATTEMPTS.get()
        if attempts is not None:
            attempts.extend(exc.request_attempts)
        raise
    attempts = _PROVIDER_HTTP_ATTEMPTS.get()
    if attempts is not None:
        attempts.extend(getattr(response, "request_attempts", []))
    return response


_GEMINI_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "summary": {"type": "STRING"},
        "parameters": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "parameter": {"type": "STRING"},
                    "result": {"type": "STRING", "nullable": True},
                    "unit": {"type": "STRING", "nullable": True},
                    "reference_range": {"type": "STRING", "nullable": True},
                    "source_flag": {"type": "STRING", "nullable": True},
                    "status": {"type": "STRING"},
                    "what_it_measures": {"type": "STRING"},
                    "unit_explanation": {"type": "STRING"},
                    "level_1_simple": {"type": "STRING"},
                    "level_2_report": {"type": "STRING"},
                    "level_3_scientific": {"type": "STRING"},
                    "simple_explanation": {"type": "STRING"},
                    "educational_significance": {"type": "STRING"},
                    "lower_level_explanation": {"type": "STRING"},
                    "higher_level_explanation": {"type": "STRING"},
                    "personalized_summary": {"type": "STRING"},
                    "related_context_summary": {"type": "STRING"},
                    "medical_education_translation": {
                        "type": "OBJECT",
                        "properties": {
                            "purpose": {"type": "STRING"},
                            "why_tested": {"type": "STRING"},
                            "lower_levels": {"type": "STRING"},
                            "higher_levels": {"type": "STRING"},
                            "possible_lower_associations": {
                                "type": "ARRAY",
                                "items": {"type": "STRING"},
                            },
                            "possible_higher_associations": {
                                "type": "ARRAY",
                                "items": {"type": "STRING"},
                            },
                            "associated_symptoms": {
                                "type": "ARRAY",
                                "items": {"type": "STRING"},
                            },
                            "influencing_factors": {
                                "type": "ARRAY",
                                "items": {"type": "STRING"},
                            },
                            "threshold_contexts": {
                                "type": "ARRAY",
                                "items": {"type": "STRING"},
                            },
                            "source_contexts": {
                                "type": "ARRAY",
                                "items": {"type": "STRING"},
                            },
                            "cannot_establish": {"type": "STRING"},
                        },
                        "required": [
                            "purpose",
                            "why_tested",
                            "lower_levels",
                            "higher_levels",
                            "possible_lower_associations",
                            "possible_higher_associations",
                            "associated_symptoms",
                            "influencing_factors",
                            "threshold_contexts",
                            "source_contexts",
                            "cannot_establish",
                        ],
                    },
                    "limitations": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                },
                "required": [
                    "parameter",
                    "result",
                    "unit",
                    "reference_range",
                    "source_flag",
                    "status",
                    "what_it_measures",
                    "simple_explanation",
                    "educational_significance",
                    "lower_level_explanation",
                    "higher_level_explanation",
                    "personalized_summary",
                    "medical_education_translation",
                    "limitations",
                ],
            },
        },
        "important_notes": {"type": "ARRAY", "items": {"type": "STRING"}},
        "missing_information": {"type": "ARRAY", "items": {"type": "STRING"}},
        "disclaimer": {"type": "STRING"},
    },
    "required": [
        "summary",
        "parameters",
        "important_notes",
        "missing_information",
        "disclaimer",
    ],
}

_GEMINI_EN_PARAM_PROPS = {
    k: v
    for k, v in _GEMINI_RESPONSE_SCHEMA["properties"]["parameters"]["items"]["properties"].items()
    if k != "medical_education_translation"
}
_GEMINI_EN_PARAM_REQUIRED = [
    k
    for k in _GEMINI_RESPONSE_SCHEMA["properties"]["parameters"]["items"]["required"]
    if k != "medical_education_translation"
]
_GEMINI_RESPONSE_SCHEMA_EN = {
    **_GEMINI_RESPONSE_SCHEMA,
    "properties": {
        **_GEMINI_RESPONSE_SCHEMA["properties"],
        "parameters": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": _GEMINI_EN_PARAM_PROPS,
                "required": _GEMINI_EN_PARAM_REQUIRED,
            },
        },
    },
}


class GeminiProvider(BaseAIProvider):
    name = "gemini"

    def __init__(
        self,
        api_key: str = GEMINI_API_KEY,
        model: str = GEMINI_MODEL,
        base_url: str = GEMINI_BASE_URL,
        enabled_flag: bool = GEMINI_ENABLED,
    ) -> None:
        self._api_key = api_key
        self.model = model
        self._base_url = base_url.rstrip("/")
        self._enabled_flag = enabled_flag

    @property
    def configured(self) -> bool:
        return bool(self._api_key)

    @property
    def enabled(self) -> bool:
        return self._enabled_flag and self.name not in DISABLED_AI_PROVIDERS

    async def generate_explanation(
        self,
        report: ReportExtractionResponse,
        target_parameters: list[ParameterRecord],
        language: str = "en",
    ) -> StructuredExplanationOutput:
        requested_language, validation_retry, validation_retry_hint = (
            _resolve_prompt_options(self, language)
        )
        url = f"{self._base_url}/models/{self.model}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self._api_key,
        }
        gen_config: dict[str, Any] = {
            "temperature": 0.15,
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json",
            "responseSchema": (
                _GEMINI_RESPONSE_SCHEMA_EN
                if requested_language == "en"
                else _GEMINI_RESPONSE_SCHEMA
            ),
        }
        if "gemini-3" in self.model.lower():
            gen_config["thinkingConfig"] = {"thinkingLevel": "minimal"}

        payload = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": build_sanitized_explanation_prompt(
                            report,
                            target_parameters,
                            requested_language,
                            validation_retry=validation_retry,
                            validation_retry_hint=validation_retry_hint,
                        )}
                    ],
                }
            ],
            "generationConfig": gen_config,
        }
        try:
            data = await _provider_post_json(
                url=url, headers=headers, json_body=payload
            )
        except ProviderCallError as exc:
            if exc.category == "bad_request" and "thinkingConfig" in gen_config:
                gen_config.pop("thinkingConfig", None)
                data = await _provider_post_json(
                    url=url, headers=headers, json_body=payload
                )
            else:
                raise
        try:
            text = data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderCallError(
                "malformed_response",
                "Gemini response lacked explanation content.",
                retryable=False,
                failure_reason="missing_response_content",
            ) from exc
        if not isinstance(text, str):
            raise ProviderCallError(
                "malformed_response",
                "Gemini response content was not text.",
                retryable=False,
                failure_reason="non_text_response_content",
            )
        return parse_explanation_json(text)


class OpenAICompatibleProvider(BaseAIProvider):
    """Shared async adapter for OpenAI-compatible Chat Completions APIs (Groq, Cerebras, OpenRouter, Hugging Face)."""

    def __init__(
        self,
        *,
        name: str,
        api_key: str,
        model: str,
        base_url: str,
        enabled_flag: bool,
        use_json_response_format: bool = True,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.name = name
        self._api_key = api_key
        self.model = model
        self._base_url = base_url.rstrip("/")
        self._enabled_flag = enabled_flag
        self._use_json_response_format = use_json_response_format
        self._extra_headers = extra_headers or {}

    @property
    def configured(self) -> bool:
        return bool(self._api_key)

    @property
    def enabled(self) -> bool:
        return self._enabled_flag and self.name not in DISABLED_AI_PROVIDERS

    async def generate_explanation(
        self,
        report: ReportExtractionResponse,
        target_parameters: list[ParameterRecord],
        language: str = "en",
    ) -> StructuredExplanationOutput:
        requested_language, validation_retry, validation_retry_hint = (
            _resolve_prompt_options(self, language)
        )
        url = f"{self._base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self._api_key}",
            **self._extra_headers,
        }
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": build_sanitized_explanation_prompt(
                        report,
                        target_parameters,
                        requested_language,
                        validation_retry=validation_retry,
                        validation_retry_hint=validation_retry_hint,
                    ),
                },
            ],
            "temperature": 0.15,
            "max_tokens": 8192,
        }
        if self._use_json_response_format:
            body["response_format"] = {"type": "json_object"}

        data = await _provider_post_json(
            url=url, headers=headers, json_body=body
        )
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderCallError(
                "malformed_response",
                f"{self.name} response lacked explanation content.",
                retryable=False,
                failure_reason="missing_response_content",
            ) from exc
        if not isinstance(content, str):
            raise ProviderCallError(
                "malformed_response",
                f"{self.name} response content was not text.",
                retryable=False,
                failure_reason="non_text_response_content",
            )
        return parse_explanation_json(content)


def _build_sarvam_prompt(
    *,
    report: ReportExtractionResponse,
    target_parameters: list[ParameterRecord],
    language: str,
    validation_retry: bool = False,
    validation_retry_hint: str | None = None,
) -> str:
    """Build a Sarvam-specific prompt that emphasizes exact JSON and source facts."""
    base_prompt = build_sanitized_explanation_prompt(
        report,
        target_parameters,
        language,
        validation_retry=validation_retry,
        validation_retry_hint=validation_retry_hint,
    )
    language_name = {"en": "English", "hi": "Hindi", "gu": "Gujarati"}.get(
        language, "English"
    )
    english_note = (
        "For English requests, omit medical_education_translation (or set it to null).\n"
        if language == "en"
        else ""
    )
    return (
        "SARVAM JSON-ONLY RESPONSE MODE\n"
        f"Output language: {language_name}. "
        "Return exactly one valid JSON object and no surrounding text, Markdown, "
        "code fence, commentary, or reasoning trace.\n"
        "Use the exact Hermeneus top-level and parameter structure supplied below.\n"
        f"{english_note}"
        "Every parameter name, result, unit, reference interval, and source flag "
        "must exactly match the supplied source object. Do not omit parameters.\n"
        "Use only supplied verified medical evidence. Never invent evidence, "
        "citations, symptoms, causes, thresholds, diagnoses, prescriptions, "
        "dosages, or specimen context. If specimen context is unknown, explicitly state "
        "that the specimen is unknown and the explanation is withheld, without guessing "
        "blood or urine.\n"
        "After generating the JSON, internally verify it is syntactically valid "
        "and every required field is present before returning it.\n\n"
        f"{base_prompt}"
    )


class SarvamProvider(BaseAIProvider):
    """Sarvam V2 chat-completions adapter for Indian-language explanations."""

    name = "sarvam"

    def __init__(
        self,
        api_key: str = SARVAM_API_KEY,
        model: str = SARVAM_MODEL,
        base_url: str = SARVAM_BASE_URL,
        enabled_flag: bool = SARVAM_ENABLED,
    ) -> None:
        self._api_key = api_key
        self.model = model
        self._base_url = base_url.rstrip("/")
        self._enabled_flag = enabled_flag

    @property
    def configured(self) -> bool:
        return bool(self._api_key)

    @property
    def enabled(self) -> bool:
        return self._enabled_flag and self.name not in DISABLED_AI_PROVIDERS

    async def generate_explanation(
        self,
        report: ReportExtractionResponse,
        target_parameters: list[ParameterRecord],
        language: str = "en",
    ) -> StructuredExplanationOutput:
        requested_language, validation_retry, validation_retry_hint = (
            _resolve_prompt_options(self, language)
        )
        url = f"{self._base_url}/v2/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "api-subscription-key": self._api_key,
        }
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": _build_sarvam_prompt(
                        report=report,
                        target_parameters=target_parameters,
                        language=requested_language,
                        validation_retry=validation_retry,
                        validation_retry_hint=validation_retry_hint,
                    ),
                },
            ],
            "temperature": 0.15,
            "top_p": 0.95,
            "max_tokens": 8192,
            "stream": False,
            "n": 1,
        }
        if (
            "sarvam-105b" in self.model.lower()
            and "conversations" not in self.model.lower()
        ):
            # Disable default medium reasoning so thinking tokens do not exhaust max_tokens or timeout.
            body["reasoning_effort"] = "none"
        data = await _provider_post_json(
            url=url,
            headers=headers,
            json_body=body,
        )
        try:
            choice = data["choices"][0]
            message = choice["message"]
            content = message.get("content")
            refusal = message.get("refusal")
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderCallError(
                "malformed_response",
                "Sarvam response lacked explanation content.",
                retryable=False,
                failure_reason="missing_response_content",
            ) from exc
        finish_reason = choice.get("finish_reason")
        if finish_reason in {"length", "content_filter", "tool_calls", "function_call"}:
            raise ProviderCallError(
                "malformed_response",
                "Sarvam returned an unusable incomplete or filtered response.",
                retryable=False,
                failure_reason=f"sarvam_finish_{finish_reason}",
            )
        if refusal:
            raise ProviderCallError(
                "malformed_response",
                "Sarvam refused to produce the requested explanation.",
                retryable=False,
                failure_reason="provider_refusal",
            )
        if not isinstance(content, str):
            if isinstance(content, list):
                text_parts = [
                    part.get("text")
                    for part in content
                    if isinstance(part, dict) and isinstance(part.get("text"), str)
                ]
                content = "".join(text_parts).strip()
            if not isinstance(content, str) or not content:
                raise ProviderCallError(
                    "malformed_response",
                    "Sarvam response content was not text.",
                    retryable=False,
                    failure_reason="non_text_response_content",
                )
        return parse_explanation_json(content)


# Concise plain-language glossary used exclusively by the deterministic offline fallback.
_DETERMINISTIC_MEASURES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b(?:haemoglobin|hemoglobin|\bhb\b)", re.I), "Measures the oxygen-carrying protein inside red blood cells."),
    (re.compile(r"\b(?:rbc|red\s+blood\s+cell)", re.I), "Counts the red blood cells that transport oxygen throughout the body."),
    (re.compile(r"\b(?:wbc|leukocyte|tlc|white\s+blood)", re.I), "Counts white blood cells, which are part of the body's immune defense."),
    (re.compile(r"\b(?:platelet|plt)\b", re.I), "Counts blood platelets, which help form clots to stop bleeding."),
    (re.compile(r"\b(?:hct|haematocrit|hematocrit|pcv)\b", re.I), "Measures the percentage of blood volume made up of red blood cells."),
    (re.compile(r"\bmcv\b|\bmean\s+corpuscular\s+volume\b", re.I), "Indicates the average size of your red blood cells."),
    (re.compile(r"\bmchc?\b|\bmean\s+corpuscular\s+h", re.I), "Estimates the amount or concentration of hemoglobin inside each red blood cell."),
    (re.compile(r"\brdw\b", re.I), "Shows how much variation there is in the size of your red blood cells."),
    (re.compile(r"\b(?:neutrophil|lymphocyte|monocyte|eosinophil|basophil)s?\b", re.I), "Measures the proportion or count of this specific type of white blood cell."),
    (re.compile(r"\b(?:alt|sgpt|ast|sgot|alkaline\s+phosphatase|alp|ggt)\b", re.I), "Measures an enzyme commonly checked alongside liver and biliary health markers."),
    (re.compile(r"\bbilirubin\b", re.I), "Measures a yellow breakdown pigment processed mainly by the liver and bile ducts."),
    (re.compile(r"\b(?:albumin|globulin|total\s+protein|a:g)\b", re.I), "Measures blood proteins involved in nutrition, fluid balance, and immune function."),
    (re.compile(r"\b(?:glucose|hba1c|glycated\s+h|eag)\b", re.I), "Checks blood sugar levels or average glucose exposure over time."),
    (re.compile(r"\b(?:creatinine|urea|bun|egfr|uric\s+acid)\b", re.I), "Checked to evaluate how well the kidneys filter waste products from the blood."),
    (re.compile(r"\b(?:sodium|potassium|chloride|bicarbonate|calcium)\b", re.I), "Measures blood electrolytes that help regulate hydration, nerves, and muscles."),
    (re.compile(r"\b(?:tsh|t3|t4|thyroid|triiodothyronine|thyroxine)\b", re.I), "Checked to monitor hormones that regulate the thyroid gland and metabolism."),
    (re.compile(r"\b(?:vitamin\s+b12|vitamin\s+d|ferritin|crp|c-reactive)\b", re.I), "Measures a nutrient store, vitamin level, or general inflammation marker in blood."),
    (re.compile(r"\b(?:colour|color|appearance|specific\s+gravity|ph|protein|ketone|nitrite|leukocyte\s+esterase|pus|cast|crystal|bacteria|yeast)\b", re.I), "Records a physical, chemical, or microscopic observation from the laboratory specimen."),
]

_WHITE_CELL_FALLBACK_RE = re.compile(
    r"\b(?:wbc|white\s+blood\s+cells?|leukocyte\s+count|tlc|pus\s+cells?)\b",
    re.I,
)

_LOCALIZED_FALLBACK_COPY = {
    "en": {
        "summary": "A simple summary of the laboratory results recorded in this report.",
        "value": "The report records {result} for {parameter}.",
        "missing_value": "The report does not include a result for {parameter}.",
        "unit": " Unit: {unit}.",
        "range": " Printed reference interval: {range}.",
        "within_range": "This value is within the interval printed in the report.",
        "below_range": "This value is below the interval printed in the report.",
        "above_range": "This value is above the interval printed in the report.",
        "flagged": "The report includes a flag for this result.",
        "other": "This result is described only using information printed in the report.",
        "what": "A verified plain-language explanation is unavailable.",
        "unavailable": "Verified medical context is unavailable in this language.",
        "not_diagnosis": "This result alone cannot diagnose a condition.",
        "limitation": "A verified medical explanation is unavailable.",
        "note": "This describes only information recorded in the report; it is not a diagnosis.",
        "disclaimer": "Educational information only; this is not a diagnosis or treatment advice. Review results with a qualified healthcare professional.",
        "blood": "blood",
        "urine": "urine",
        "other_specimen": "specimen",
        "unknown": "specimen",
        "specimen_measure": "The specimen type is unknown, so the explanation is withheld.",
        "association_unavailable": "A verified translation of this medical evidence is unavailable.",
        "missing_information": "{parameter}: no result was recorded in the report.",
    },
    "hi": {
        "summary": "यह रिपोर्ट में दर्ज प्रयोगशाला परिणामों का सरल सार है।",
        "value": "रिपोर्ट में {parameter} के लिए {result} दर्ज है।",
        "missing_value": "रिपोर्ट में {parameter} का परिणाम दर्ज नहीं है।",
        "unit": " इकाई: {unit}।",
        "range": " रिपोर्ट की संदर्भ सीमा: {range}।",
        "within_range": "यह मान रिपोर्ट में दी गई सीमा के भीतर है।",
        "below_range": "यह मान रिपोर्ट में दी गई सीमा से कम है।",
        "above_range": "यह मान रिपोर्ट में दी गई सीमा से अधिक है।",
        "flagged": "रिपोर्ट में इस परिणाम के साथ एक संकेत दिया गया है।",
        "other": "इस परिणाम की तुलना रिपोर्ट में दी गई जानकारी से की गई है।",
        "what": "इस जाँच का सत्यापित हिंदी विवरण अभी उपलब्ध नहीं है।",
        "unavailable": "इस जाँच की चिकित्सकीय जानकारी का सत्यापित हिंदी अनुवाद अभी उपलब्ध नहीं है।",
        "not_diagnosis": "केवल इस परिणाम से किसी बीमारी का निदान नहीं किया जा सकता।",
        "limitation": "चिकित्सकीय जानकारी का सत्यापित हिंदी अनुवाद उपलब्ध नहीं है।",
        "note": "यह केवल रिपोर्ट में दर्ज जानकारी का वर्णन है; निदान नहीं।",
        "disclaimer": "यह केवल शैक्षिक जानकारी है; यह निदान या उपचार की सलाह नहीं है। अपने परिणामों पर योग्य स्वास्थ्यकर्मी से चर्चा करें।",
        "blood": "रक्त",
        "urine": "मूत्र",
        "other_specimen": "नमूने",
        "unknown": "नमूने",
        "specimen_measure": "{specimen} नमूने में दर्ज परिणाम।",
        "unknown_specimen": "नमूने का प्रकार स्पष्ट नहीं है; इसलिए इस जाँच की व्याख्या रोकी गई है।",
        "association_unavailable": "इस चिकित्सकीय जानकारी का सत्यापित हिंदी अनुवाद उपलब्ध नहीं है।",
        "missing_information": "{parameter}: रिपोर्ट में मान उपलब्ध नहीं है।",
    },
    "gu": {
        "summary": "આ અહેવાલમાં નોંધાયેલા લેબોરેટરી પરિણામોનો સરળ સારાંશ છે.",
        "value": "અહેવાલમાં {parameter} માટે {result} નોંધાયું છે.",
        "missing_value": "અહેવાલમાં {parameter}નું પરિણામ નોંધાયેલું નથી.",
        "unit": " એકમ: {unit}.",
        "range": " અહેવાલની સંદર્ભ શ્રેણી: {range}.",
        "within_range": "આ પરિણામ અહેવાલમાં આપેલી શ્રેણીની અંદર છે.",
        "below_range": "આ પરિણામ અહેવાલમાં આપેલી શ્રેણીથી ઓછું છે.",
        "above_range": "આ પરિણામ અહેવાલમાં આપેલી શ્રેણીથી વધુ છે.",
        "flagged": "અહેવાલમાં આ પરિણામ સાથે એક સંકેત આપેલો છે.",
        "other": "આ પરિણામની સરખામણી અહેવાલમાં આપેલી માહિતી સાથે કરવામાં આવી છે.",
        "what": "આ પરીક્ષણનું ચકાસાયેલ ગુજરાતી વર્ણન હાલમાં ઉપલબ્ધ નથી.",
        "unavailable": "આ પરીક્ષણની તબીબી માહિતીનો ચકાસાયેલ ગુજરાતી અનુવાદ હાલમાં ઉપલબ્ધ નથી.",
        "not_diagnosis": "માત્ર આ પરિણામથી કોઈ રોગનું નિદાન કરી શકાતું નથી.",
        "limitation": "તબીબી માહિતીનો ચકાસાયેલ ગુજરાતી અનુવાદ ઉપલબ્ધ નથી.",
        "note": "આ ફક્ત અહેવાલમાં નોંધાયેલી માહિતીનું વર્ણન છે; નિદાન નથી.",
        "disclaimer": "આ ફક્ત શૈક્ષણિક માહિતી છે; તે નિદાન કે સારવારની સલાહ નથી. તમારા પરિણામ અંગે યોગ્ય આરોગ્ય નિષ્ણાત સાથે ચર્ચા કરો.",
        "blood": "રક્ત",
        "urine": "મૂત્ર",
        "other_specimen": "નમૂના",
        "unknown": "નમૂના",
        "specimen_measure": "{specimen}માં નોંધાયેલ પરિણામ.",
        "unknown_specimen": "નમૂનાનો પ્રકાર સ્પષ્ટ નથી; તેથી આ પરીક્ષણની સમજૂતી આપવામાં આવતી નથી.",
        "association_unavailable": "આ તબીબી માહિતીનો ચકાસાયેલ ગુજરાતી અનુવાદ ઉપલબ્ધ નથી.",
        "missing_information": "{parameter}: અહેવાલમાં પરિણામ ઉપલબ્ધ નથી.",
    },
}


def _lookup_what_it_measures(parameter_name: str) -> str:
    for pattern, desc in _DETERMINISTIC_MEASURES:
        if pattern.search(parameter_name):
            return desc
    return f"Reports the laboratory measurement or observation for '{parameter_name}'."


def _parse_numeric(text: str | None) -> float | None:
    if text is None:
        return None
    cleaned = text.strip().replace(",", "")
    m = re.fullmatch(r"[-+]?\d+(?:\.\d+)?", cleaned)
    return float(m.group(0)) if m else None


def _evaluate_numeric_status(
    value_str: str | None,
    ref_str: str | None,
    flag_str: str | None,
) -> tuple[ExplanationStatus, str]:
    if value_str is None:
        return (
            "missing_value",
            "This field was blank or not reported in the uploaded laboratory document.",
        )

    flag_norm = (flag_str or "").strip().lower()
    if flag_norm in {"l", "low"}:
        return (
            "below_range",
            f"The report marks this value ({value_str}) with flag '{flag_str}' (below the printed interval).",
        )
    if flag_norm in {"h", "high"}:
        return (
            "above_range",
            f"The report marks this value ({value_str}) with flag '{flag_str}' (above the printed interval).",
        )
    if flag_str and "within" not in flag_norm and flag_norm not in {"-", "—", "none", "normal"}:
        return (
            "flagged",
            f"The laboratory attached flag/remark '{flag_str}' to the reported value ({value_str}).",
        )

    val_num = _parse_numeric(value_str)
    if ref_str:
        m = re.search(
            r"([-+]?\d[\d,]*(?:\.\d+)?)\s*(?:[-–—]|to)\s*([-+]?\d[\d,]*(?:\.\d+)?)",
            ref_str,
            re.I,
        )
        if m and val_num is not None:
            low = float(m.group(1).replace(",", ""))
            high = float(m.group(2).replace(",", ""))
            if val_num < low:
                return (
                    "below_range",
                    f"The reported value ({value_str}) is below the reference range ({ref_str}) printed by this laboratory.",
                )
            if val_num > high:
                return (
                    "above_range",
                    f"The reported value ({value_str}) is above the reference range ({ref_str}) printed by this laboratory.",
                )
            return (
                "within_range",
                f"The reported value ({value_str}) falls within the reference range ({ref_str}) printed by this laboratory.",
            )

        lt_m = re.search(r"(?:<|≤|less\s+than)\s*([-+]?\d[\d,]*(?:\.\d+)?)", ref_str, re.I)
        if lt_m and val_num is not None:
            ceiling = float(lt_m.group(1).replace(",", ""))
            if val_num > ceiling:
                return (
                    "above_range",
                    f"The reported value ({value_str}) is above the reference threshold ({ref_str}) printed by this laboratory.",
                )
            return (
                "within_range",
                f"The reported value ({value_str}) is within the threshold ({ref_str}) printed by this laboratory.",
            )

        return (
            "qualitative_reported",
            f"The report states '{value_str}' alongside reference context '{ref_str}'.",
        )

    return (
        "range_unavailable",
        f"The report states '{value_str}', and no laboratory reference interval was supplied beside it.",
    )


class LocalDeterministicProvider(BaseAIProvider):
    """Always-available deterministic educational template fallback when external AI providers are unavailable."""

    name = "local_deterministic"
    model = "hermeneus-deterministic-v1"

    @property
    def configured(self) -> bool:
        return True

    @property
    def enabled(self) -> bool:
        return LOCAL_FALLBACK_ENABLED and "local" not in DISABLED_AI_PROVIDERS and self.name not in DISABLED_AI_PROVIDERS

    @staticmethod
    def _localized_explanation(
        src: ParameterRecord,
        xai,
        language: str,
        *,
        report_specimen: str | None = None,
        all_records: list[ParameterRecord] | None = None,
    ) -> ParameterExplanation:
        copy = _LOCALIZED_FALLBACK_COPY[language]
        education = lookup_medical_education(
            src.parameter,
            unit=src.unit,
            remarks=src.remarks,
            section_context=getattr(src, "section_context", None),
            report_specimen=report_specimen,
        )
        depth = build_progressive_depth(
            record=src,
            xai=xai,
            education=education,
            all_records=all_records or [src],
            language=language,
        )
        specimen = copy.get(education.specimen_context, copy["unknown"])
        if src.value is None:
            simple = copy["missing_value"].format(parameter=src.parameter)
        else:
            simple = copy["value"].format(
                parameter=src.parameter,
                result=src.value,
            )
        if src.unit:
            simple += copy["unit"].format(unit=src.unit)
        if src.reference_range:
            simple += copy["range"].format(range=src.reference_range)
        if src.value is not None:
            simple += " " + copy.get(xai.classification, copy["other"])

        if education.specimen_context == "unknown" and _WHITE_CELL_FALLBACK_RE.search(
            src.parameter
        ):
            measure = copy["specimen_measure"]
            if language != "en":
                measure = copy["unknown_specimen"]
            simple += " " + measure
        elif education.specimen_context == "urine":
            measure = copy["specimen_measure"].format(specimen=specimen)
        else:
            measure = copy["what"]
        unavailable = copy["unavailable"]
        association_unavailable = copy["association_unavailable"]
        translated_education = MedicalEducationTranslation(
            purpose=measure + " " + unavailable,
            why_tested=unavailable,
            lower_levels=unavailable,
            higher_levels=unavailable,
            possible_lower_associations=[
                association_unavailable
                for _ in education.possible_lower_associations
            ],
            possible_higher_associations=[
                association_unavailable
                for _ in education.possible_higher_associations
            ],
            associated_symptoms=[
                association_unavailable for _ in education.associated_symptoms
            ],
            influencing_factors=[
                association_unavailable for _ in education.influencing_factors
            ],
            threshold_contexts=[
                association_unavailable for _ in education.thresholds
            ],
            source_contexts=[
                association_unavailable for _ in education.sources
            ],
            cannot_establish=copy["not_diagnosis"],
        )
        return ParameterExplanation(
            parameter=src.parameter,
            result=src.value,
            unit=src.unit,
            reference_range=src.reference_range,
            source_flag=src.result_flag,
            status=xai.classification,
            what_it_measures=measure,
            simple_explanation=simple,
            educational_significance=unavailable,
            what_this_does_not_tell_us=copy["not_diagnosis"],
            limitations=[copy["limitation"]],
            lower_level_explanation=unavailable,
            higher_level_explanation=unavailable,
            personalized_summary="",
            unit_explanation=depth["unit_explanation"],
            level_1_simple=depth["level_1_simple"],
            level_2_report=depth["level_2_report"],
            level_3_scientific=depth["level_3_scientific"],
            related_context_summary=depth["related_context_summary"],
            medical_education_translation=translated_education,
            xai=xai,
        )

    async def generate_explanation(
        self,
        report: ReportExtractionResponse,
        target_parameters: list[ParameterRecord],
        language: str = "en",
    ) -> StructuredExplanationOutput:
        requested_language, _, _ = _resolve_prompt_options(self, language)
        report_specimen = (getattr(getattr(report, "metadata", None), "fields", None) or {}).get("specimen")
        explained: list[ParameterExplanation] = []
        missing_info: list[str] = []
        missing_count = 0
        no_range_count = 0

        for src in target_parameters:
            xai = evaluate_parameter_xai(src, report.parameters)
            what_it_measures, why_checked = lookup_educational_purpose(src.parameter)

            if requested_language in _LOCALIZED_FALLBACK_COPY and (
                requested_language != "en"
                or (
                    lookup_medical_education(
                        src.parameter,
                        unit=src.unit,
                        remarks=src.remarks,
                        section_context=getattr(src, "section_context", None),
                        report_specimen=report_specimen,
                    ).specimen_context
                    == "unknown"
                    and _WHITE_CELL_FALLBACK_RE.search(src.parameter)
                )
            ):
                explained.append(
                    self._localized_explanation(
                        src,
                        xai,
                        requested_language,
                        report_specimen=report_specimen,
                        all_records=report.parameters,
                    )
                )
                if src.value is None:
                    missing_count += 1
                    missing_info.append(
                        _LOCALIZED_FALLBACK_COPY[requested_language][
                            "missing_information"
                        ].format(parameter=src.parameter)
                    )
                elif src.reference_range is None:
                    no_range_count += 1
                continue

            if src.value is None:
                missing_count += 1
                simple_text = xai.why_classified_summary
                missing_info.append(f"{src.parameter}: observed result missing in report.")
            else:
                if src.reference_range is None:
                    no_range_count += 1
                simple_text = xai.why_classified_summary

            related_note = ""
            if xai.related_parameters:
                rel_names = ", ".join(rp.parameter for rp in xai.related_parameters[:4])
                related_note = (
                    f"Co-occurring markers in this report ({xai.related_parameters[0].group}): "
                    f"{rel_names}. Reviewed together only for clinical context; correlation is not assumed."
                )

            education = lookup_medical_education(
                src.parameter,
                unit=src.unit,
                remarks=src.remarks,
                section_context=getattr(src, "section_context", None),
                report_specimen=report_specimen,
            )
            depth = build_progressive_depth(
                record=src,
                xai=xai,
                education=education,
                all_records=report.parameters,
                language=requested_language,
            )

            explained.append(
                ParameterExplanation(
                    parameter=src.parameter,
                    result=src.value,
                    unit=src.unit,
                    reference_range=src.reference_range,
                    source_flag=src.result_flag,
                    status=xai.classification,
                    what_it_measures=what_it_measures,
                    simple_explanation=simple_text[:1000],
                    educational_significance=why_checked[:1000],
                    what_this_does_not_tell_us=xai.what_this_does_not_tell_us[:800],
                    additional_context_note=related_note[:800],
                    limitations=xai.limitations[:10],
                    unit_explanation=depth["unit_explanation"],
                    level_1_simple=depth["level_1_simple"],
                    level_2_report=depth["level_2_report"],
                    level_3_scientific=depth["level_3_scientific"],
                    related_context_summary=depth["related_context_summary"],
                    xai=xai,
                )
            )

        if requested_language in {"hi", "gu"}:
            copy = _LOCALIZED_FALLBACK_COPY[requested_language]
            return StructuredExplanationOutput(
                summary=copy["summary"],
                parameters=explained,
                important_notes=[copy["note"]],
                missing_information=missing_info[:15],
                disclaimer=copy["disclaimer"],
            )

        summary = (
            f"Generated plain-language educational summaries for {len(explained)} extracted "
            "laboratory item(s) directly from your uploaded report without external AI inference."
        )
        if missing_count or no_range_count:
            summary += (
                f" Note: {missing_count} item(s) had missing values and "
                f"{no_range_count} item(s) had no printed reference range."
            )

        notes: list[str] = [
            "Explanations are based strictly on values and reference intervals printed in the source report.",
            "External AI models were not used for this response (deterministic educational fallback).",
        ]
        if requested_language != "en":
            notes.append(
                "The requested translation could not be generated by the local deterministic fallback; "
                "evidence-backed medical education is shown in English."
            )
        if report.antibiotic_sensitivity_panels:
            total_ab = sum(p.total_count for p in report.antibiotic_sensitivity_panels)
            notes.append(
                f"Document also includes {total_ab} antibiotic susceptibility panel entries preserved separately."
            )

        return StructuredExplanationOutput(
            summary=summary,
            parameters=explained,
            important_notes=notes,
            missing_information=missing_info[:15],
            disclaimer=EDUCATIONAL_DISCLAIMER,
        )


def build_configured_providers() -> list[BaseAIProvider]:
    """Instantiate provider adapters ordered strictly by configured `AI_PROVIDER_PRIORITY`."""
    catalog: dict[str, BaseAIProvider] = {
        "gemini": GeminiProvider(),
        "groq": OpenAICompatibleProvider(
            name="groq",
            api_key=GROQ_API_KEY,
            model=GROQ_MODEL,
            base_url=GROQ_BASE_URL,
            enabled_flag=GROQ_ENABLED,
        ),
        "cerebras": OpenAICompatibleProvider(
            name="cerebras",
            api_key=CEREBRAS_API_KEY,
            model=CEREBRAS_MODEL,
            base_url=CEREBRAS_BASE_URL,
            enabled_flag=CEREBRAS_ENABLED,
        ),
        "openrouter": OpenAICompatibleProvider(
            name="openrouter",
            api_key=OPENROUTER_API_KEY,
            model=OPENROUTER_MODEL,
            base_url=OPENROUTER_BASE_URL,
            enabled_flag=OPENROUTER_ENABLED,
            use_json_response_format=False,
            extra_headers={
                "HTTP-Referer": "https://hermeneus.local",
                "X-Title": "Hermeneus",
            },
        ),
        "sarvam": SarvamProvider(),
        "huggingface": OpenAICompatibleProvider(
            name="huggingface",
            api_key=HUGGINGFACE_API_KEY,
            model=HUGGINGFACE_MODEL,
            base_url=HUGGINGFACE_BASE_URL,
            enabled_flag=HUGGINGFACE_ENABLED,
            use_json_response_format=False,
        ),
        "local": LocalDeterministicProvider(),
        "local_deterministic": LocalDeterministicProvider(),
    }

    seen: set[str] = set()
    ordered: list[BaseAIProvider] = []
    for raw_name in AI_PROVIDER_PRIORITY:
        key = raw_name.strip().lower()
        provider = catalog.get(key)
        if provider and provider.name not in seen:
            seen.add(provider.name)
            ordered.append(provider)

    # Ensure deterministic fallback is appended unless explicitly disabled
    local = catalog["local"]
    if local.name not in seen and local.enabled:
        ordered.append(local)
    return ordered


def get_all_provider_statuses() -> list[ProviderOperationalStatus]:
    providers = build_configured_providers()
    statuses: list[ProviderOperationalStatus] = []
    for rank, prov in enumerate(providers, start=1):
        snap = TELEMETRY_REGISTRY.snapshot(prov.name)
        statuses.append(
            ProviderOperationalStatus(
                provider=prov.name,
                priority_rank=rank,
                configured=prov.configured,
                enabled=prov.enabled,
                model=prov.model,
                **snap,
            )
        )
    return statuses
