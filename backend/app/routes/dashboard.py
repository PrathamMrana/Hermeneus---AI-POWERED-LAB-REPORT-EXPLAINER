"""Authenticated user dashboard route returning user-scoped metrics and recent activity."""

from fastapi import APIRouter, Depends

from app.schemas.dashboard import DashboardResponse
from app.services.auth_service import AuthenticatedUser, require_authenticated_user
from app.services.report_store import get_user_dashboard

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get(
    "",
    response_model=DashboardResponse,
    summary="Get authenticated user dashboard summary",
)
def read_dashboard(
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> DashboardResponse:
    return get_user_dashboard(current_user.to_profile())
