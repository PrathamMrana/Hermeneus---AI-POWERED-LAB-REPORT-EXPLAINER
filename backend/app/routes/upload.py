"""Authenticated multi-format laboratory report upload and extraction API routes."""

import asyncio
from pathlib import Path
import anyio
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status

from app.core.config import (
    ALLOWED_EXTENSIONS,
    DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
    MAX_UPLOAD_SIZE_BYTES,
    MAX_UPLOAD_SIZE_MB,
    UPLOAD_RATE_LIMIT_PER_MIN,
)
from app.core.rate_limit import enforce_rate_limit, get_client_key
from app.schemas.report import ReportExtractionResponse
from app.services.auth_service import AuthenticatedUser, require_authenticated_user
from app.services.document_extractor import (
    DocumentExtractionError,
    extract_document_by_format,
)
from app.services.parameter_parser import parse_extracted_report
from app.services.report_store import (
    find_duplicate_for_user,
    new_report_id,
    save_user_report,
)
from app.services.storage_service import (
    compute_sha256,
    delete_private_document,
    is_mime_type_compatible,
    save_private_document,
)

router = APIRouter(prefix="/api/reports", tags=["Reports"])

_READ_CHUNK_SIZE = 1024 * 1024  # 1 MB chunks for bounded in-memory reading


async def _read_bounded_bytes(upload: UploadFile, max_bytes: int) -> bytes:
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await upload.read(_READ_CHUNK_SIZE)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=(
                    f"File exceeds the maximum allowed upload size of "
                    f"{MAX_UPLOAD_SIZE_MB} MB."
                ),
            )
        chunks.append(chunk)
    return b"".join(chunks)


@router.post(
    "/upload",
    response_model=ReportExtractionResponse,
    summary="Upload and extract a multi-format laboratory report for the authenticated user",
    description=(
        "Requires authentication. Accepts PDF, DOCX, DOC, TXT, RTF, ODT, JPG, JPEG, and PNG medical reports, "
        "enforces extension/MIME/signature/archive bounds, extracts normalized text and tables for documents, "
        "validates images without OCR, persists the result scoped "
        "to the authenticated user, and returns structured JSON."
    ),
)
async def upload_report_document(
    request: Request,
    file: UploadFile = File(...),
    allow_duplicate: bool = Query(default=False),
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> ReportExtractionResponse:
    enforce_rate_limit(
        "report_upload",
        get_client_key(request, suffix=current_user.id),
        max_requests=UPLOAD_RATE_LIMIT_PER_MIN,
    )

    original_filename = Path(file.filename or "").name
    if not original_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A laboratory report file with a valid filename is required.",
        )

    extension = Path(original_filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        detected = extension or "unknown format"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported file type ({detected}). Accepted formats: "
                "PDF (.pdf), Word (.docx, .doc), OpenDocument (.odt), Rich Text (.rtf), Text (.txt), and Images (.jpg, .jpeg, .png)."
            ),
        )

    if not is_mime_type_compatible(extension, file.content_type):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Uploaded MIME type ({file.content_type}) does not match the {extension} file extension."
            ),
        )

    try:
        file_bytes = await _read_bounded_bytes(file, MAX_UPLOAD_SIZE_BYTES)
    finally:
        await file.close()

    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The uploaded {extension} file is empty (0 bytes).",
        )

    try:
        normalized_doc = await asyncio.wait_for(
            anyio.to_thread.run_sync(extract_document_by_format, file_bytes, extension),
            timeout=DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail={
                "message": "Document processing timed out before extraction could complete.",
                "code": "processing_timeout",
            },
        ) from exc
    except DocumentExtractionError as exc:
        if exc.code in {"scanned_pdf_no_ocr", "tool_unavailable"}:
            raise HTTPException(
                status_code=exc.status_code,
                detail={"message": str(exc), "code": exc.code},
            ) from exc
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc

    file_sha256 = compute_sha256(file_bytes)
    if not allow_duplicate:
        duplicate = find_duplicate_for_user(current_user.id, file_sha256)
        if duplicate is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": (
                        f"You have already uploaded an identical report ({duplicate['filename']}). "
                        "You can open the existing report from your history or confirm uploading a copy."
                    ),
                    "code": "duplicate_report",
                    "existing_report_id": duplicate["id"],
                    "existing_filename": duplicate["filename"],
                    "existing_created_at": duplicate["created_at"],
                },
            )

    parsed = parse_extracted_report(normalized_doc.document_data)

    # Merge adapter-level document metadata conservatively only when text parser didn't set it
    for mk, mv in normalized_doc.document_metadata.items():
        if mv and mk not in parsed.metadata.fields:
            parsed.metadata.fields[mk] = mv

    # Populate format-specific structure & transparent warnings cleanly
    updated_structure = parsed.document_structure.model_copy(
        update={
            "source_format": normalized_doc.source_format,
            "page_count": normalized_doc.page_count,
            "scanned_page_numbers": normalized_doc.scanned_page_numbers,
        }
    )
    combined_warnings = list(dict.fromkeys([*normalized_doc.warnings, *parsed.warnings]))
    combined_unsupported = list(
        dict.fromkeys(
            [
                *normalized_doc.unsupported_content_warnings,
                *parsed.unsupported_content_warnings,
            ]
        )
    )

    report_id = new_report_id()
    storage_rel_path: str | None = None
    response_payload = ReportExtractionResponse(
        success=True,
        filename=original_filename,
        file_size_bytes=len(file_bytes),
        source_format=normalized_doc.source_format,
        report_type=parsed.report_type,
        extracted_text=normalized_doc.document_data.extracted_text,
        normalized_text=parsed.normalized_text,
        document_structure=updated_structure,
        metadata=parsed.metadata,
        parameters=parsed.parameters,
        narrative_findings=parsed.narrative_findings,
        antibiotic_sensitivity_panels=parsed.antibiotic_sensitivity_panels,
        parameter_count=len(parsed.parameters),
        complete_count=parsed.complete_count,
        partial_count=parsed.partial_count,
        ambiguous_count=parsed.ambiguous_count,
        failed_count=parsed.failed_count,
        warnings=combined_warnings,
        unsupported_content_warnings=combined_unsupported,
    )

    try:
        storage_rel_path = save_private_document(
            current_user.id,
            report_id,
            file_bytes,
            extension=extension,
        )
        _, created_at = save_user_report(
            user_id=current_user.id,
            report_id=report_id,
            filename=original_filename,
            content_sha256=file_sha256,
            file_size_bytes=len(file_bytes),
            storage_rel_path=storage_rel_path,
            extraction=response_payload,
        )
    except Exception:
        delete_private_document(storage_rel_path)
        raise

    return response_payload.model_copy(
        update={"report_id": report_id, "created_at": created_at}
    )
