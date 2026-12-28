"""Regression tests for AI provider error classification, HTTP 413 adaptive chunking, quota handling, and deterministic fallback."""

import asyncio
from types import SimpleNamespace

import pytest

from app.schemas.explanation import ParameterExplanation, StructuredExplanationOutput
from app.schemas.report import ParameterRecord
from app.services.ai_providers import (
    BaseAIProvider,
    LocalDeterministicProvider,
    ProviderCallError,
    _classify_http_status,
)
from app.services.explanation_service import _run_provider_in_chunks


def _make_report(params: list[ParameterRecord]):
    return SimpleNamespace(
        report_type="laboratory_parameters",
        metadata=SimpleNamespace(fields={"specimen": "EDTA blood and serum"}),
        parameters=params,
        narrative_findings=[],
        antibiotic_sensitivity_panels=[],
    )


def _dummy_output(params: list[ParameterRecord]) -> StructuredExplanationOutput:
    return StructuredExplanationOutput(
        summary="Educational explanation summary.",
        parameters=[
            ParameterExplanation(
                parameter=p.parameter,
                result=p.value,
                unit=p.unit,
                reference_range=p.reference_range,
                result_flag=p.result_flag,
                status="within_range",
                what_it_measures=f"Measures {p.parameter}.",
                simple_explanation=f"{p.parameter} result is {p.value}.",
                plain_explanation=f"{p.parameter} result is {p.value}.",
                level_1_simple=f"{p.parameter} simple explanation.",
                level_2_report=f"Your actual result for {p.parameter} is {p.value}.",
                level_3_scientific=f"{p.parameter} scientific overview.",
            )
            for p in params
        ],
        disclaimer="For educational purposes only; not a medical diagnosis.",
    )


def test_http_status_classification_distinguishes_errors():
    e413 = _classify_http_status(413, None)
    assert e413.category == "payload_too_large"
    assert e413.retryable is False
    assert e413.trigger_cooldown is False
    assert e413.provider_status_code == 413

    e402 = _classify_http_status(402, None)
    assert e402.retryable is False
    assert e402.trigger_cooldown is True
    assert e402.failure_reason == "account_or_tier_limit"

    e401 = _classify_http_status(401, None)
    assert e401.category == "auth_error"
    assert e401.retryable is False
    assert e401.trigger_cooldown is True

    e429_transient = _classify_http_status(429, "1.5", '{"error": "Rate limit exceeded, try again"}')
    assert e429_transient.category == "rate_limit"
    assert e429_transient.retryable is True
    assert e429_transient.retry_after_seconds == 1.5

    e429_quota = _classify_http_status(429, None, '{"error": {"code": "insufficient_quota", "message": "Exceeded your current quota"}}')
    assert e429_quota.category == "quota_exhausted"
    assert e429_quota.retryable is False
    assert e429_quota.trigger_cooldown is True


class _PayloadLimitedProvider(BaseAIProvider):
    name = "mock_groq_413"
    model = "mock-model"

    def __init__(self, max_params: int):
        self.max_params = max_params
        self.call_sizes: list[int] = []

    @property
    def configured(self) -> bool:
        return True

    @property
    def enabled(self) -> bool:
        return True

    async def generate_explanation(self, report, parameters, language="en"):
        self.call_sizes.append(len(parameters))
        if len(parameters) > self.max_params:
            raise ProviderCallError(
                "payload_too_large",
                "Provider rejected request payload as too large.",
                retryable=False,
                trigger_cooldown=False,
                failure_reason="payload_too_large",
                provider_status_code=413,
            )
        return _dummy_output(parameters)


def test_http_413_adaptively_splits_chunk_and_succeeds():
    params = [
        ParameterRecord(parameter="Hemoglobin", value="13.4", unit="g/dL", reference_range="13.0–17.0"),
        ParameterRecord(parameter="RBC Count", value="4.8", unit="10^6/µL", reference_range="4.5–5.9"),
        ParameterRecord(parameter="WBC Count", value="7.2", unit="10^3/µL", reference_range="4.0–11.0"),
        ParameterRecord(parameter="Platelets", value="240", unit="10^3/µL", reference_range="150–450"),
    ]
    report = _make_report(params)
    provider = _PayloadLimitedProvider(max_params=2)

    result = asyncio.run(_run_provider_in_chunks(provider, report, params, language="en"))
    assert len(result.parameters) == 4
    assert {p.parameter for p in result.parameters} == {p.parameter for p in params}
    assert 4 in provider.call_sizes
    assert 2 in provider.call_sizes


def test_http_413_single_parameter_reraises_for_waterfall():
    params = [
        ParameterRecord(parameter="Hemoglobin", value="13.4", unit="g/dL", reference_range="13.0–17.0"),
    ]
    report = _make_report(params)
    provider = _PayloadLimitedProvider(max_params=0)

    with pytest.raises(ProviderCallError) as exc_info:
        asyncio.run(_run_provider_in_chunks(provider, report, params, language="en"))
    assert exc_info.value.category == "payload_too_large"


@pytest.mark.parametrize("language", ["en", "hi", "gu"])
def test_deterministic_fallback_provides_all_three_levels(language: str):
    params = [
        ParameterRecord(parameter="HbA1c", value="6.1", unit="%", reference_range="4.0–5.6", result_flag="HIGH"),
        ParameterRecord(parameter="Ferritin", value="22", unit="ng/mL", reference_range="30–300", result_flag="LOW"),
    ]
    report = _make_report(params)
    provider = LocalDeterministicProvider()
    result = asyncio.run(provider.generate_explanation(report, params, language=language))
    assert provider.name == "local_deterministic"
    for item in result.parameters:
        assert item.level_1_simple.strip()
        assert item.level_2_report.strip()
        assert item.level_3_scientific.strip()
        assert item.unit_explanation.strip()
