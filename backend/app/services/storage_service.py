"""Safe private DOCX storage and validation utilities (no public static URLs)."""

import hashlib
import io
import os
from pathlib import Path
import shutil
import tempfile
import zipfile

import httpx
from PIL import Image, UnidentifiedImageError

from app.core.config import (
    MAX_DOCX_ARCHIVE_ENTRIES,
    MAX_DOCX_UNCOMPRESSED_BYTES,
    MAX_DOCX_UNCOMPRESSED_MB,
    PRIVATE_UPLOAD_DIR,
    STORAGE_BACKEND,
    SUPABASE_SERVICE_ROLE_KEY,
    SUPABASE_STORAGE_BUCKET,
    SUPABASE_URL,
)
from app.services.docx_extractor import InvalidDocxError

_ZIP_MAGIC_HEADERS = (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")
_JPEG_MAGIC_HEADER = b"\xff\xd8\xff"
_PNG_MAGIC_HEADER = b"\x89PNG\r\n\x1a\n"
_IMAGE_MAX_PIXELS = 40_000_000  # 40 MP decompression bomb guard

_ALLOWED_MIMES_BY_EXT: dict[str, set[str]] = {
    ".pdf": {"application/pdf", "application/x-pdf", "application/octet-stream", ""},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/zip",
        "application/octet-stream",
        "",
    },
    ".doc": {
        "application/msword",
        "application/vnd.ms-word",
        "application/octet-stream",
        "",
    },
    ".txt": {"text/plain", "text/txt", "application/octet-stream", ""},
    ".rtf": {"application/rtf", "text/rtf", "application/x-rtf", "application/octet-stream", ""},
    ".odt": {
        "application/vnd.oasis.opendocument.text",
        "application/zip",
        "application/octet-stream",
        "",
    },
    ".jpg": {"image/jpeg", "image/jpg", "image/pjpeg", "application/octet-stream", ""},
    ".jpeg": {"image/jpeg", "image/jpg", "image/pjpeg", "application/octet-stream", ""},
    ".png": {"image/png", "image/x-png", "application/octet-stream", ""},
}


def compute_sha256(file_bytes: bytes) -> str:
    return hashlib.sha256(file_bytes).hexdigest()


def is_mime_type_compatible(extension: str, content_type: str | None) -> bool:
    """Validate uploaded MIME header loosely enough for browser quirks while rejecting mismatched categories."""
    cleaned = (content_type or "").split(";", 1)[0].strip().lower()
    allowed = _ALLOWED_MIMES_BY_EXT.get(extension.lower(), set())
    return cleaned in allowed


def validate_zip_archive_security(
    file_bytes: bytes,
    *,
    format_label: str = "DOCX",
) -> None:
    """Validate ZIP magic bytes and expansion limits to reject disguised files and ZIP bombs."""
    if not file_bytes or not file_bytes.startswith(_ZIP_MAGIC_HEADERS):
        raise InvalidDocxError(
            f"Invalid {format_label} file. File signature does not match a valid {format_label} archive."
        )

    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes), "r") as archive:
            infos = archive.infolist()
            if len(infos) > MAX_DOCX_ARCHIVE_ENTRIES:
                raise InvalidDocxError(
                    f"Uploaded {format_label} contains too many internal archive entries and was rejected."
                )
            total_uncompressed = 0
            for info in infos:
                # Reject suspicious path traversal inside ZIP member names
                if ".." in Path(info.filename).parts or info.filename.startswith(("/", "\\")):
                    raise InvalidDocxError(
                        f"Uploaded {format_label} archive contains invalid entry paths and was rejected."
                    )
                total_uncompressed += max(0, info.file_size)
                if total_uncompressed > MAX_DOCX_UNCOMPRESSED_BYTES:
                    raise InvalidDocxError(
                        f"Uploaded {format_label} expands beyond the {MAX_DOCX_UNCOMPRESSED_MB} MB safety limit."
                    )
    except InvalidDocxError:
        raise
    except (zipfile.BadZipFile, OSError, ValueError) as exc:
        raise InvalidDocxError(f"Corrupted or unreadable {format_label} archive.") from exc


def validate_docx_security(file_bytes: bytes) -> None:
    """Preserved wrapper validating DOCX magic bytes and archive expansion limits."""
    validate_zip_archive_security(file_bytes, format_label="DOCX")


def validate_image_security(file_bytes: bytes, extension: str) -> tuple[str, int, int]:
    """
    Validate image magic bytes, container format, pixel dimensions, and full image integrity.

    Returns `(detected_format, width, height)` on success or raises `ValueError` with a safe message.
    """
    ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
    if ext not in {".jpg", ".jpeg", ".png"}:
        raise ValueError(f"Unsupported image extension ({ext}). Accepted image formats: .jpg, .jpeg, .png.")

    if not file_bytes:
        raise ValueError(f"The uploaded {ext} file is empty (0 bytes).")

    expected_format = "PNG" if ext == ".png" else "JPEG"
    expected_magic = _PNG_MAGIC_HEADER if expected_format == "PNG" else _JPEG_MAGIC_HEADER
    if not file_bytes.startswith(expected_magic):
        raise ValueError(
            f"Invalid {ext.lstrip('.').upper()} file. File signature does not match a valid {expected_format} image."
        )

    try:
        with Image.open(io.BytesIO(file_bytes)) as probe:
            if probe.format != expected_format:
                raise ValueError(
                    f"Image content format ({probe.format or 'unknown'}) does not match the {ext} file extension."
                )
            width, height = probe.size
            if width <= 0 or height <= 0:
                raise ValueError("Uploaded image has invalid dimensions.")
            if width * height > _IMAGE_MAX_PIXELS:
                raise ValueError(
                    "Uploaded image dimensions exceed the maximum allowed pixel limit."
                )
            probe.verify()

        with Image.open(io.BytesIO(file_bytes)) as decoded:
            decoded.load()
            return expected_format, width, height
    except ValueError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValueError("Uploaded image exceeds safe decompression limits and was rejected.") from exc
    except (UnidentifiedImageError, SyntaxError, OSError) as exc:
        raise ValueError(
            f"Corrupted or unreadable {ext.lstrip('.').upper()} image file."
        ) from exc


def save_private_document(
    user_id: str,
    report_id: str,
    file_bytes: bytes,
    extension: str = ".docx",
) -> str:
    """
    Persist validated document bytes safely via atomic temporary file into a restricted user directory.

    Returns the relative path under `PRIVATE_UPLOAD_DIR`.
    """
    ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
    if not ext.lstrip(".").isalnum() or len(ext) > 8:
        raise ValueError("Invalid target upload extension.")

    rel_key = f"{user_id}/{report_id}{ext}"

    if STORAGE_BACKEND == "supabase":
        _supabase_upload_private_object(rel_key, file_bytes)
        return rel_key

    safe_user_dir = (PRIVATE_UPLOAD_DIR / user_id).resolve()
    if safe_user_dir.parent != PRIVATE_UPLOAD_DIR.resolve():
        raise ValueError("Invalid storage user directory.")
    safe_user_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(PRIVATE_UPLOAD_DIR, 0o700)
        os.chmod(safe_user_dir, 0o700)
    except OSError:
        pass

    target_file = (safe_user_dir / f"{report_id}{ext}").resolve()
    if target_file.parent != safe_user_dir:
        raise ValueError("Invalid target upload filename.")

    tmp_fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=ext, dir=str(safe_user_dir))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(tmp_fd, "wb") as handle:
            handle.write(file_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target_file)
        try:
            os.chmod(target_file, 0o600)
        except OSError:
            pass
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    return str(Path(user_id) / f"{report_id}{ext}")


def save_private_docx(user_id: str, report_id: str, file_bytes: bytes) -> str:
    return save_private_document(user_id, report_id, file_bytes, extension=".docx")


def delete_private_document(storage_rel_path: str | None) -> None:
    """Safely remove a stored private document file if present within `PRIVATE_UPLOAD_DIR` or Supabase private bucket."""
    if not storage_rel_path:
        return
    if STORAGE_BACKEND == "supabase":
        _supabase_delete_private_object(storage_rel_path)
        return
    base = PRIVATE_UPLOAD_DIR.resolve()
    target = (base / storage_rel_path).resolve()
    try:
        target.relative_to(base)
    except ValueError:
        return
    target.unlink(missing_ok=True)


def delete_private_docx(storage_rel_path: str | None) -> None:
    delete_private_document(storage_rel_path)


def _require_supabase_storage_config() -> tuple[str, str, str]:
    if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY or not SUPABASE_STORAGE_BUCKET:
        raise RuntimeError(
            "SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, and SUPABASE_STORAGE_BUCKET must be set when STORAGE_BACKEND=supabase."
        )
    return SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, SUPABASE_STORAGE_BUCKET


def _supabase_headers(service_key: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {service_key}",
        "apikey": service_key,
    }


def _supabase_upload_private_object(rel_key: str, file_bytes: bytes) -> None:
    base_url, service_key, bucket = _require_supabase_storage_config()
    url = f"{base_url}/storage/v1/object/{bucket}/{rel_key.lstrip('/')}"
    headers = {
        **_supabase_headers(service_key),
        "Content-Type": "application/octet-stream",
        "x-upsert": "false",
    }
    response = httpx.post(url, headers=headers, content=file_bytes, timeout=20.0)
    response.raise_for_status()


def _supabase_delete_private_object(rel_key: str) -> None:
    base_url, service_key, bucket = _require_supabase_storage_config()
    url = f"{base_url}/storage/v1/object/{bucket}/{rel_key.lstrip('/')}"
    response = httpx.delete(url, headers=_supabase_headers(service_key), timeout=15.0)
    if response.status_code not in (200, 204, 404):
        response.raise_for_status()


def create_private_signed_url(storage_rel_path: str, expires_in: int = 120) -> str:
    """Create a short-lived signed download URL for an authenticated user's private Supabase object."""
    base_url, service_key, bucket = _require_supabase_storage_config()
    url = f"{base_url}/storage/v1/object/sign/{bucket}/{storage_rel_path.lstrip('/')}"
    response = httpx.post(
        url,
        headers={**_supabase_headers(service_key), "Content-Type": "application/json"},
        json={"expiresIn": max(30, min(600, int(expires_in)))},
        timeout=15.0,
    )
    response.raise_for_status()
    signed_path = response.json().get("signedURL", "")
    if not signed_path:
        raise RuntimeError("Supabase Storage did not return a signed URL.")
    return f"{base_url}/storage/v1{signed_path}" if signed_path.startswith("/") else signed_path


def delete_user_private_storage(user_id: str) -> None:
    """Delete all private stored files belonging to `user_id` upon account deletion."""
    if STORAGE_BACKEND == "supabase":
        base_url, service_key, bucket = _require_supabase_storage_config()
        list_url = f"{base_url}/storage/v1/object/list/{bucket}"
        resp = httpx.post(
            list_url,
            headers={**_supabase_headers(service_key), "Content-Type": "application/json"},
            json={"prefix": f"{user_id}/", "limit": 1000, "offset": 0},
            timeout=15.0,
        )
        if resp.status_code == 200:
            prefixes = [
                f"{user_id}/{item['name']}"
                for item in (resp.json() or [])
                if isinstance(item, dict) and item.get("name")
            ]
            if prefixes:
                httpx.delete(
                    f"{base_url}/storage/v1/object/{bucket}",
                    headers={**_supabase_headers(service_key), "Content-Type": "application/json"},
                    json={"prefixes": prefixes},
                    timeout=15.0,
                )
        return

    base = PRIVATE_UPLOAD_DIR.resolve()
    user_dir = (base / user_id).resolve()
    try:
        user_dir.relative_to(base)
    except ValueError:
        return
    if user_dir.exists() and user_dir.is_dir():
        shutil.rmtree(user_dir, ignore_errors=True)
