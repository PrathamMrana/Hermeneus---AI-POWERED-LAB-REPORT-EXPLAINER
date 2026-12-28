"""Authenticated API routes for Health Timeline & Longitudinal Report Comparison."""

from fastapi import APIRouter, Depends, Request

from app.core.config import AI_RATE_LIMIT_PER_MIN
from app.core.rate_limit import enforce_rate_limit, get_client_key
from app.schemas.auth import UserProfileResponse
from app.schemas.timeline import (
    TimelineCompareRequest,
    TimelineCompareResponse,
    TimelineExplainRequest,
    TimelineExplainResponse,
    TimelineReportsListResponse,
)
from app.services.auth_service import require_authenticated_user
from app.services.timeline_service import (
    compare_user_reports,
    explain_timeline_comparison,
    list_timeline_reports,
)

router = APIRouter(prefix="/api/reports/timeline", tags=["timeline"])


@router.get("/reports", response_model=TimelineReportsListResponse)
async def get_timeline_reports(
    current_user: UserProfileResponse = Depends(require_authenticated_user),
) -> TimelineReportsListResponse:
    """List the authenticated user's uploaded reports with verified/ambiguous/missing date status."""
    return list_timeline_reports(current_user.id)


@router.post("/compare", response_model=TimelineCompareResponse)
async def post_compare_reports(
    payload: TimelineCompareRequest,
    current_user: UserProfileResponse = Depends(require_authenticated_user),
) -> TimelineCompareResponse:
    """Compare parameters across two or more reports owned by the authenticated user."""
    return compare_user_reports(
        user_id=current_user.id,
        report_ids=payload.report_ids,
        language=payload.language,
    )


@router.post("/explain", response_model=TimelineExplainResponse)
async def post_explain_timeline(
    request: Request,
    payload: TimelineExplainRequest,
    current_user: UserProfileResponse = Depends(require_authenticated_user),
) -> TimelineExplainResponse:
    """Generate a strictly grounded, safety-validated summary of observed changes."""
    enforce_rate_limit(
        "ai_explain",
        get_client_key(request, suffix=current_user.id),
        max_requests=AI_RATE_LIMIT_PER_MIN,
    )
    return await explain_timeline_comparison(
        user_id=current_user.id,
        report_ids=payload.report_ids,
        language=payload.language,
    )
