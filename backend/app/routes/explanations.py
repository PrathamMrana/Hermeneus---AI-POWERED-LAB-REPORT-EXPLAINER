"""Authenticated AI explanation generation, retrieval, and admin provider status routes."""

import hmac
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.core.config import (
    ADMIN_EMAILS,
    ADMIN_STATUS_KEY,
    AI_PROVIDER_PRIORITY,
    AI_RATE_LIMIT_PER_MIN,
    APP_ENV,
    AI_EXPLANATIONS_ENABLED,
)
from app.core.rate_limit import enforce_rate_limit, get_client_key
from app.schemas.explanation import (
    DeterministicReportXAIResponse,
    ExplainReportRequest,
    ProvidersStatusResponse,
    ReportExplanationResponse,
)
from app.services.ai_providers import TELEMETRY_REGISTRY, get_all_provider_statuses
from app.services.auth_service import AuthenticatedUser, require_authenticated_user
from app.services.explanation_service import (
    generate_report_explanation,
    get_cached_report_explanation,
    get_report_deterministic_xai,
)

router = APIRouter(tags=["AI Explanations"])


@router.get(
    "/api/reports/{report_id}/xai",
    response_model=DeterministicReportXAIResponse,
    summary="Fetch immediate deterministic Layer-1 XAI evidence, math, and any cached AI explanations",
)
def read_report_xai(
    report_id: str,
    language: str = Query(default="en", pattern="^(en|hi|gu)$"),
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> DeterministicReportXAIResponse:
    return get_report_deterministic_xai(
        user_id=current_user.id,
        report_id=report_id,
        language=language,
    )


@router.get(
    "/api/reports/{report_id}/explanation",
    response_model=ReportExplanationResponse | None,
    summary="Fetch cached plain-language explanation for a user-owned report",
)
def read_cached_explanation(
    report_id: str,
    parameter: str | None = Query(default=None, max_length=256),
    language: str = Query(default="en", pattern="^(en|hi|gu)$"),
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> ReportExplanationResponse | None:
    return get_cached_report_explanation(
        user_id=current_user.id,
        report_id=report_id,
        parameter=parameter,
        language=language,
    )


@router.post(
    "/api/reports/{report_id}/explain",
    response_model=ReportExplanationResponse,
    summary="Generate or return cached plain-language educational explanation for a report",
)
async def explain_report(
    report_id: str,
    request: Request,
    payload: ExplainReportRequest | None = None,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> ReportExplanationResponse:
    enforce_rate_limit(
        "ai_explain",
        get_client_key(request, suffix=current_user.id),
        max_requests=AI_RATE_LIMIT_PER_MIN,
    )
    req_body = payload or ExplainReportRequest()
    return await generate_report_explanation(
        user_id=current_user.id,
        report_id=report_id,
        parameter=req_body.parameter,
        regenerate=req_body.regenerate,
        language=req_body.language,
    )


@router.get(
    "/api/ai/providers/status",
    response_model=ProvidersStatusResponse,
    summary="Administrator view of configured AI explanation providers and circuit breaker health",
)
def provider_operational_status(
    request: Request,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> ProvidersStatusResponse:
    supplied_admin_key = (request.headers.get("X-Admin-Key") or "").strip()
    admin_key_ok = bool(ADMIN_STATUS_KEY) and hmac.compare_digest(
        supplied_admin_key, ADMIN_STATUS_KEY
    )
    email_admin_ok = bool(ADMIN_EMAILS) and current_user.email.lower() in ADMIN_EMAILS

    if ADMIN_STATUS_KEY or ADMIN_EMAILS:
        if not (admin_key_ok or email_admin_ok):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Administrator privileges required to view provider diagnostics.",
            )
    elif APP_ENV == "production":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access is disabled until ADMIN_EMAILS or ADMIN_STATUS_KEY is configured.",
        )

    return ProvidersStatusResponse(
        ai_explanations_enabled=AI_EXPLANATIONS_ENABLED,
        priority_order=AI_PROVIDER_PRIORITY,
        telemetry=TELEMETRY_REGISTRY.summary(),
        providers=get_all_provider_statuses(),
    )
