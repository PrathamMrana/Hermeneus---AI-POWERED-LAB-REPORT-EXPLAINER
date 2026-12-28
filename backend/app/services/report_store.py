"""User-scoped persistence, search/filtering, pagination, ownership checks, and dashboard metrics."""

import json
import math
import uuid
from fastapi import HTTPException, status

from app.db.database import get_db_connection, utc_now_iso
from app.schemas.auth import UserProfileResponse
from app.schemas.dashboard import (
    ActivityLogItem,
    DashboardResponse,
    DashboardSummaryMetrics,
    DeleteReportResponse,
    ProcessingStatus,
    ReportHistoryResponse,
    ReportSummaryItem,
)
from app.schemas.report import ReportExtractionResponse
from app.services.storage_service import delete_private_docx

_ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "filename": "filename",
    "parameter_count": "parameter_count",
}


def derive_processing_status(resp: ReportExtractionResponse) -> ProcessingStatus:
    if not resp.success or resp.failed_count > 0:
        return "failed"
    if resp.partial_count > 0 or resp.ambiguous_count > 0 or any(
        p.missing_count > 0 for p in resp.antibiotic_sensitivity_panels
    ):
        return "partial"
    return "processed"


def find_duplicate_for_user(user_id: str, content_sha256: str) -> dict | None:
    """Return existing report summary if `user_id` already uploaded identical content bytes."""
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT id, filename, created_at
            FROM reports
            WHERE user_id = ? AND content_sha256 = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (user_id, content_sha256),
        ).fetchone()
        return dict(row) if row is not None else None


def save_user_report(
    user_id: str,
    report_id: str,
    filename: str,
    content_sha256: str,
    file_size_bytes: int,
    storage_rel_path: str | None,
    extraction: ReportExtractionResponse,
) -> tuple[str, str]:
    """Persist an extracted report owned exclusively by `user_id`."""
    now = utc_now_iso()
    proc_status = derive_processing_status(extraction)
    extraction_with_meta = extraction.model_copy(
        update={
            "report_id": report_id,
            "created_at": now,
            "file_size_bytes": file_size_bytes,
        }
    )
    metadata_json = json.dumps(
        {
            "parameter_count": extraction.parameter_count,
            "report_type": extraction.report_type,
        }
    )
    result_json = extraction_with_meta.model_dump_json()

    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO reports (
                id, user_id, filename, content_sha256, file_size_bytes, storage_rel_path,
                processing_status, report_type, parameter_count, complete_count,
                partial_count, ambiguous_count, failed_count, metadata_json, result_json,
                error_message, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?)
            """,
            (
                report_id,
                user_id,
                filename,
                content_sha256,
                file_size_bytes,
                storage_rel_path,
                proc_status,
                extraction.report_type,
                extraction.parameter_count,
                extraction.complete_count,
                extraction.partial_count,
                extraction.ambiguous_count,
                extraction.failed_count,
                metadata_json,
                result_json,
                now,
                now,
            ),
        )
        conn.execute(
            """
            INSERT INTO activity_logs (user_id, report_id, action, summary, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                report_id,
                "report_uploaded",
                f"Processed {extraction.source_format.upper()} report ({extraction.parameter_count} parameters extracted)",
                now,
            ),
        )

    return report_id, now


def _row_to_summary(row) -> ReportSummaryItem:
    return ReportSummaryItem(
        id=row["id"],
        filename=row["filename"],
        file_size_bytes=row["file_size_bytes"],
        processing_status=row["processing_status"],
        report_type=row["report_type"],
        parameter_count=row["parameter_count"],
        complete_count=row["complete_count"],
        partial_count=row["partial_count"],
        ambiguous_count=row["ambiguous_count"],
        failed_count=row["failed_count"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def get_user_dashboard(user_profile: UserProfileResponse) -> DashboardResponse:
    with get_db_connection() as conn:
        agg = conn.execute(
            """
            SELECT
                COUNT(*) AS total_reports,
                COALESCE(SUM(CASE WHEN processing_status IN ('processed', 'partial') THEN 1 ELSE 0 END), 0) AS processed_reports,
                COALESCE(SUM(CASE WHEN processing_status IN ('failed', 'attention') THEN 1 ELSE 0 END), 0) AS failed_or_pending_reports,
                COALESCE(SUM(parameter_count), 0) AS total_parameters_extracted
            FROM reports
            WHERE user_id = ?
            """,
            (user_profile.id,),
        ).fetchone()

        recent_rows = conn.execute(
            """
            SELECT
                id, filename, file_size_bytes, processing_status, report_type,
                parameter_count, complete_count, partial_count, ambiguous_count,
                failed_count, created_at, updated_at
            FROM reports
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 5
            """,
            (user_profile.id,),
        ).fetchall()

        activity_rows = conn.execute(
            """
            SELECT id, action, summary, report_id, created_at
            FROM activity_logs
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 8
            """,
            (user_profile.id,),
        ).fetchall()

    return DashboardResponse(
        user=user_profile,
        summary=DashboardSummaryMetrics(
            total_reports=agg["total_reports"] if agg else 0,
            processed_reports=agg["processed_reports"] if agg else 0,
            failed_or_pending_reports=agg["failed_or_pending_reports"] if agg else 0,
            total_parameters_extracted=agg["total_parameters_extracted"] if agg else 0,
        ),
        recent_reports=[_row_to_summary(r) for r in recent_rows],
        recent_activity=[
            ActivityLogItem(
                id=a["id"],
                action=a["action"],
                summary=a["summary"],
                report_id=a["report_id"],
                created_at=a["created_at"],
            )
            for a in activity_rows
        ],
    )


def list_user_reports(
    user_id: str,
    query: str = "",
    status_filter: str = "all",
    sort_by: str = "created_at",
    sort_dir: str = "desc",
    page: int = 1,
    page_size: int = 10,
) -> ReportHistoryResponse:
    clauses = ["user_id = ?"]
    params: list = [user_id]

    q_clean = query.strip()
    if q_clean:
        clauses.append("(LOWER(filename) LIKE ? OR LOWER(report_type) LIKE ?)")
        pattern = f"%{q_clean.lower()}%"
        params.extend([pattern, pattern])

    if status_filter and status_filter != "all":
        clauses.append("processing_status = ?")
        params.append(status_filter)

    where_sql = " AND ".join(clauses)
    order_col = _ALLOWED_SORT_COLUMNS.get(sort_by, "created_at")
    order_dir = "ASC" if sort_dir.lower() == "asc" else "DESC"

    safe_page_size = max(1, min(page_size, 50))
    safe_page = max(1, page)
    offset = (safe_page - 1) * safe_page_size

    with get_db_connection() as conn:
        total_row = conn.execute(
            f"SELECT COUNT(*) AS cnt FROM reports WHERE {where_sql}",
            tuple(params),
        ).fetchone()
        total = total_row["cnt"] if total_row else 0

        rows = conn.execute(
            f"""
            SELECT
                id, filename, file_size_bytes, processing_status, report_type,
                parameter_count, complete_count, partial_count, ambiguous_count,
                failed_count, created_at, updated_at
            FROM reports
            WHERE {where_sql}
            ORDER BY {order_col} {order_dir}
            LIMIT ? OFFSET ?
            """,
            tuple([*params, safe_page_size, offset]),
        ).fetchall()

    total_pages = max(1, math.ceil(total / safe_page_size)) if total > 0 else 1
    return ReportHistoryResponse(
        items=[_row_to_summary(r) for r in rows],
        total=total,
        page=safe_page,
        page_size=safe_page_size,
        total_pages=total_pages,
    )


def get_user_report_by_id(user_id: str, report_id: str) -> ReportExtractionResponse:
    """Strictly verify ownership before returning stored extraction JSON."""
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT id, result_json, created_at, file_size_bytes
            FROM reports
            WHERE id = ? AND user_id = ?
            """,
            (report_id, user_id),
        ).fetchone()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found or access denied.",
        )

    parsed = ReportExtractionResponse.model_validate_json(row["result_json"])
    if (
        parsed.report_id != row["id"]
        or parsed.created_at != row["created_at"]
        or parsed.file_size_bytes != row["file_size_bytes"]
    ):
        parsed = parsed.model_copy(
            update={
                "report_id": row["id"],
                "created_at": row["created_at"],
                "file_size_bytes": row["file_size_bytes"],
            }
        )
    return parsed


def delete_user_report_by_id(user_id: str, report_id: str) -> DeleteReportResponse:
    """Strictly verify ownership, remove stored DOCX file, and delete report record."""
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT id, storage_rel_path
            FROM reports
            WHERE id = ? AND user_id = ?
            """,
            (report_id, user_id),
        ).fetchone()
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found or access denied.",
            )

        storage_rel_path = row["storage_rel_path"]
        conn.execute(
            "DELETE FROM reports WHERE id = ? AND user_id = ?",
            (report_id, user_id),
        )
        conn.execute(
            """
            INSERT INTO activity_logs (user_id, report_id, action, summary, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, None, "report_deleted", "Deleted a stored report and associated file", utc_now_iso()),
        )

    delete_private_docx(storage_rel_path)
    return DeleteReportResponse(
        success=True,
        deleted_report_id=report_id,
        message="Report and associated file deleted permanently.",
    )


def new_report_id() -> str:
    return str(uuid.uuid4())
