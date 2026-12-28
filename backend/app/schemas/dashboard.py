"""Pydantic schemas for dashboard aggregates, report history listing, and user activity."""

from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.auth import UserProfileResponse


ProcessingStatus = Literal["processed", "partial", "attention", "failed"]


class ReportSummaryItem(BaseModel):
    id: str
    filename: str
    file_size_bytes: int
    processing_status: ProcessingStatus
    report_type: str
    parameter_count: int
    complete_count: int
    partial_count: int
    ambiguous_count: int
    failed_count: int
    created_at: str
    updated_at: str


class ActivityLogItem(BaseModel):
    id: int
    action: str
    summary: str
    report_id: str | None = None
    created_at: str


class DashboardSummaryMetrics(BaseModel):
    total_reports: int = 0
    processed_reports: int = 0
    failed_or_pending_reports: int = 0
    total_parameters_extracted: int = 0


class DashboardResponse(BaseModel):
    user: UserProfileResponse
    summary: DashboardSummaryMetrics
    recent_reports: list[ReportSummaryItem] = Field(default_factory=list)
    recent_activity: list[ActivityLogItem] = Field(default_factory=list)


class ReportHistoryResponse(BaseModel):
    items: list[ReportSummaryItem] = Field(default_factory=list)
    total: int
    page: int
    page_size: int
    total_pages: int


class DeleteReportResponse(BaseModel):
    success: bool
    deleted_report_id: str
    message: str
