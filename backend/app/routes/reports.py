"""Authenticated, user-isolated report history retrieval and deletion routes."""

from fastapi import APIRouter, Depends, Query

from app.schemas.dashboard import DeleteReportResponse, ReportHistoryResponse
from app.schemas.report import ReportExtractionResponse
from app.services.auth_service import AuthenticatedUser, require_authenticated_user
from app.services.report_store import (
    delete_user_report_by_id,
    get_user_report_by_id,
    list_user_reports,
)

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get(
    "",
    response_model=ReportHistoryResponse,
    summary="List reports belonging to the authenticated user",
)
def list_reports(
    q: str = Query(default="", max_length=100),
    status_filter: str = Query(default="all", alias="status"),
    sort_by: str = Query(default="created_at"),
    sort_dir: str = Query(default="desc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> ReportHistoryResponse:
    return list_user_reports(
        user_id=current_user.id,
        query=q,
        status_filter=status_filter,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{report_id}",
    response_model=ReportExtractionResponse,
    summary="Get full extracted details for a single user-owned report",
)
def get_report(
    report_id: str,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> ReportExtractionResponse:
    return get_user_report_by_id(user_id=current_user.id, report_id=report_id)


@router.delete(
    "/{report_id}",
    response_model=DeleteReportResponse,
    summary="Delete a user-owned report and its private stored file",
)
def delete_report(
    report_id: str,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> DeleteReportResponse:
    return delete_user_report_by_id(user_id=current_user.id, report_id=report_id)
