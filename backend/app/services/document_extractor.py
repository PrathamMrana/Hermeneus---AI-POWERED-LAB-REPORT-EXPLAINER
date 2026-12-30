"""Unified multi-format document extraction adapters normalized for the Hermeneus medical pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
import io
import logging
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from typing import Any

from lxml import etree, html as lxml_html
import pdfplumber
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.core.config import (
    DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
    MAX_PDF_PAGES,
)
from app.services.clinical_value_parser import FLAG_TOKENS, is_plausible_range
from app.services.docx_extractor import (
    ExtractedDocxData,
    ExtractedHeaderFooterItem,
    ExtractedParagraphItem,
    ExtractedTableCell,
    ExtractedTableItem,
    InvalidDocxError,
    extract_docx_content,
)
from app.services.metadata_classifier import METADATA_KEY_MAP
from app.services.storage_service import validate_image_security, validate_zip_archive_security
from app.services.text_normalizer import match_header_role

logger = logging.getLogger("hermeneus.document_extractor")

_OLE2_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
_ZIP_MAGIC = (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")
_IMAGE_MAGICS = (
    b"\x89PNG\r\n\x1a\n",
    b"\xff\xd8\xff",
    b"GIF87a",
    b"GIF89a",
    b"BM",
)

_SAFE_XML_PARSER = etree.XMLParser(
    resolve_entities=False,
    no_network=True,
    huge_tree=False,
    collect_ids=False,
)


class DocumentExtractionError(Exception):
    """Structured error raised when a document cannot be safely read or extracted."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "extraction_failed",
        status_code: int = 400,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code


@dataclass(slots=True)
class NormalizedDocumentExtraction:
    """Consistent normalized extraction contract produced by every document adapter."""

    source_format: str
    document_data: ExtractedDocxData
    page_count: int | None = None
    scanned_page_numbers: list[int] = field(default_factory=list)
    document_metadata: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    unsupported_content_warnings: list[str] = field(default_factory=list)


def _clean_text(text: str | None) -> str:
    if not text:
        return ""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)
    return re.sub(r"[ \t]+", " ", cleaned).strip()


def _make_table_item(
    table_index: int,
    raw_rows: list[list[str]],
    spans_grid: list[list[int]] | None = None,
) -> ExtractedTableItem | None:
    rows: list[list[ExtractedTableCell]] = []
    for r_idx, row in enumerate(raw_rows):
        cells: list[ExtractedTableCell] = []
        row_spans = spans_grid[r_idx] if spans_grid and r_idx < len(spans_grid) else None
        for c_idx, val in enumerate(row):
            span = row_spans[c_idx] if row_spans and c_idx < len(row_spans) else 1
            cells.append(
                ExtractedTableCell(
                    row_index=r_idx,
                    cell_index=c_idx,
                    col_span=max(1, span),
                    raw_text=_clean_text(val),
                    is_vertically_merged_continuation=False,
                )
            )
        if any(c.raw_text for c in cells):
            rows.append(cells)

    if not rows:
        return None
    return ExtractedTableItem(table_index=table_index, rows=rows)


def _build_extracted_data(
    *,
    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem],
    paragraphs: list[ExtractedParagraphItem],
    tables: list[ExtractedTableItem],
    section_count: int = 1,
    has_images: bool = False,
    unsupported_warnings: list[str] | None = None,
    page_prefixed_text: str | None = None,
) -> ExtractedDocxData:
    if page_prefixed_text is not None:
        extracted_text = page_prefixed_text
    else:
        lines: list[str] = []
        for blk in ordered_blocks:
            if isinstance(blk, ExtractedParagraphItem):
                if blk.raw_text:
                    lines.append(blk.raw_text)
            elif isinstance(blk, ExtractedTableItem):
                for r in blk.rows:
                    row_txt = " | ".join(c.raw_text or "-" for c in r)
                    if row_txt.strip(" |-"):
                        lines.append(row_txt)
        extracted_text = "\n".join(lines)

    return ExtractedDocxData(
        ordered_blocks=ordered_blocks,
        paragraphs=paragraphs,
        tables=tables,
        headers_footers=[],
        extracted_text=extracted_text,
        section_count=max(1, section_count),
        nested_table_count=0,
        has_text_boxes=False,
        text_box_count=0,
        has_embedded_objects=False,
        has_images=has_images,
        unsupported_content_warnings=list(unsupported_warnings or []),
    )


def _try_ocr_image(image: Any) -> str | None:
    """Invoke optional local Tesseract OCR only if binary + pytesseract are both available."""
    if not shutil.which("tesseract"):
        return None
    try:
        import pytesseract  # type: ignore[import-not-found]
    except ImportError:
        return None
    try:
        text = pytesseract.image_to_string(image, timeout=10)
        return _clean_text(text) or None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 1. DOCX Adapter (delegates to existing hardened python-docx extractor)
# ---------------------------------------------------------------------------
def _extract_docx_adapter(file_bytes: bytes) -> NormalizedDocumentExtraction:
    validate_zip_archive_security(file_bytes, format_label="DOCX")
    docx_data = extract_docx_content(file_bytes)
    return NormalizedDocumentExtraction(
        source_format="docx",
        document_data=docx_data,
        page_count=docx_data.section_count,
        warnings=[],
        unsupported_content_warnings=list(docx_data.unsupported_content_warnings),
    )


# ---------------------------------------------------------------------------
# 2. PDF Adapter (multi-page text, tables, encryption & scanned PDF checks)
# ---------------------------------------------------------------------------
def _point_inside_bbox(
    x0: float,
    top: float,
    x1: float,
    bottom: float,
    bbox: tuple[float, float, float, float],
) -> bool:
    cx = (x0 + x1) / 2.0
    cy = (top + bottom) / 2.0
    bx0, btop, bx1, bbottom = bbox
    return (bx0 - 2.0 <= cx <= bx1 + 2.0) and (btop - 2.0 <= cy <= bbottom + 2.0)


def _extract_pdf_adapter(file_bytes: bytes) -> NormalizedDocumentExtraction:
    head = file_bytes[:1024]
    if b"%PDF-" not in head:
        raise DocumentExtractionError(
            "Invalid PDF file. File signature does not match a valid PDF document.",
            code="invalid_signature",
            status_code=400,
        )

    doc_metadata: dict[str, str] = {}
    try:
        reader = PdfReader(io.BytesIO(file_bytes), strict=False)
        if reader.is_encrypted:
            # Allow only empty user password if metadata-only; otherwise block clearly.
            try:
                dec_res = reader.decrypt("")
            except Exception:
                dec_res = 0
            if dec_res == 0:
                raise DocumentExtractionError(
                    "This PDF is password-protected or encrypted. Please export an unlocked copy and re-upload.",
                    code="encrypted_pdf",
                    status_code=400,
                )
        page_count = len(reader.pages)
        if page_count == 0:
            raise DocumentExtractionError(
                "The uploaded PDF contains zero pages.",
                code="empty_document",
                status_code=400,
            )
        if page_count > MAX_PDF_PAGES:
            raise DocumentExtractionError(
                f"PDF exceeds the maximum supported limit of {MAX_PDF_PAGES} pages.",
                code="page_limit_exceeded",
                status_code=400,
            )
        if reader.metadata and reader.metadata.title:
            title_txt = _clean_text(str(reader.metadata.title))
            if title_txt and title_txt.lower() not in {"(anonymous)", "anonymous", "untitled", "none"}:
                doc_metadata["document_title"] = title_txt
    except DocumentExtractionError:
        raise
    except PdfReadError as exc:
        raise DocumentExtractionError(
            "Corrupted or unreadable PDF document.",
            code="corrupted_file",
            status_code=400,
        ) from exc
    except Exception as exc:
        raise DocumentExtractionError(
            "Unable to open PDF structure. The file may be corrupted.",
            code="corrupted_file",
            status_code=400,
        ) from exc

    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem] = []
    paragraphs: list[ExtractedParagraphItem] = []
    tables: list[ExtractedTableItem] = []
    scanned_pages: list[int] = []
    ocr_pages: list[int] = []
    has_images = False
    warnings: list[str] = []
    unsupported_warnings: list[str] = []
    full_page_chunks: list[str] = []

    p_idx = 0
    t_idx = 0

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            page_count = len(pdf.pages)
            for page_num, page in enumerate(pdf.pages, start=1):
                page_images = getattr(page, "images", None) or []
                if page_images:
                    has_images = True

                found_tables = sorted(
                    page.find_tables() or [],
                    key=lambda tb: tb.bbox[1],
                )
                table_bboxes = [tb.bbox for tb in found_tables]

                page_table_items: list[tuple[float, ExtractedTableItem]] = []
                for tb in found_tables:
                    raw_rows = tb.extract() or []
                    clean_rows = [
                        [_clean_text(cell) for cell in row]
                        for row in raw_rows
                        if row
                    ]
                    item = _make_table_item(t_idx, clean_rows)
                    if item is not None:
                        t_idx += 1
                        page_table_items.append((tb.bbox[1], item))

                # Extract non-table text lines in reading order cleanly
                if table_bboxes:
                    filtered_page = page.filter(
                        lambda obj: not (
                            obj.get("object_type") == "char"
                            and any(
                                _point_inside_bbox(
                                    float(obj.get("x0", 0)),
                                    float(obj.get("top", 0)),
                                    float(obj.get("x1", 0)),
                                    float(obj.get("bottom", 0)),
                                    bb,
                                )
                                for bb in table_bboxes
                            )
                        )
                    )
                    non_table_text = filtered_page.extract_text() or ""
                else:
                    filtered_page = page
                    non_table_text = page.extract_text() or ""

                # Interleave non-table text lines and tables in exact top-to-bottom page reading order
                non_table_positioned_lines: list[tuple[float, str]] = []
                if hasattr(filtered_page, "extract_text_lines"):
                    try:
                        for ln in filtered_page.extract_text_lines() or []:
                            txt_ln = _clean_text(ln.get("text"))
                            if txt_ln:
                                non_table_positioned_lines.append((float(ln.get("top", 0.0)), txt_ln))
                    except Exception:
                        non_table_positioned_lines = []

                if not non_table_positioned_lines and non_table_text.strip():
                    base_y = 0.0
                    for offset, ln_txt in enumerate(non_table_text.splitlines()):
                        cleaned_ln = _clean_text(ln_txt)
                        if cleaned_ln:
                            non_table_positioned_lines.append((base_y + offset * 0.1, cleaned_ln))

                if page_table_items:
                    events: list[tuple[float, int, Any]] = []
                    for y_pos, ln_txt in non_table_positioned_lines:
                        for expanded_ln in _split_concatenated_metadata_segments(ln_txt):
                            events.append((y_pos, 0, expanded_ln))
                    for y_pos, tbl_item in page_table_items:
                        events.append((y_pos, 1, tbl_item))
                    events.sort(key=lambda ev: (ev[0], ev[1]))

                    for _y, kind, payload_obj in events:
                        if kind == 0:
                            para = ExtractedParagraphItem(
                                paragraph_index=p_idx,
                                raw_text=payload_obj,
                                section_index=page_num - 1,
                            )
                            p_idx += 1
                            paragraphs.append(para)
                            ordered_blocks.append(para)
                        else:
                            tables.append(payload_obj)
                            ordered_blocks.append(payload_obj)
                else:
                    for _y, ln_txt in non_table_positioned_lines:
                        for expanded_ln in _split_concatenated_metadata_segments(ln_txt):
                            para = ExtractedParagraphItem(
                                paragraph_index=p_idx,
                                raw_text=expanded_ln,
                                section_index=page_num - 1,
                            )
                            p_idx += 1
                            paragraphs.append(para)
                            ordered_blocks.append(para)

                raw_page_all_text = page.extract_text() or ""
                if not raw_page_all_text.strip() and not page_table_items:
                    # Check optional local OCR only when no selectable text exists
                    ocr_text: str | None = None
                    if hasattr(page, "to_image"):
                        try:
                            img = page.to_image(resolution=200).original
                            ocr_text = _try_ocr_image(img)
                        except Exception:
                            ocr_text = None
                    if ocr_text:
                        ocr_pages.append(page_num)
                        for line in ocr_text.splitlines():
                            cleaned_line = _clean_text(line)
                            if cleaned_line:
                                para = ExtractedParagraphItem(
                                    paragraph_index=p_idx,
                                    raw_text=cleaned_line,
                                    section_index=page_num - 1,
                                )
                                p_idx += 1
                                paragraphs.append(para)
                                ordered_blocks.append(para)
                        full_page_chunks.append(f"[Page {page_num} - OCR]\n{ocr_text}")
                    else:
                        scanned_pages.append(page_num)
                else:
                    parts: list[str] = [f"[Page {page_num}]"]
                    if non_table_text.strip():
                        parts.append(non_table_text.strip())
                    for _, tbl_item in page_table_items:
                        for row in tbl_item.rows:
                            parts.append(" | ".join(c.raw_text or "-" for c in row))
                    full_page_chunks.append("\n".join(parts))

    except DocumentExtractionError:
        raise
    except Exception as exc:
        raise DocumentExtractionError(
            "Failed while parsing PDF pages. The document may be damaged or use unsupported encoding.",
            code="corrupted_file",
            status_code=400,
        ) from exc

    if scanned_pages and len(scanned_pages) == page_count and not paragraphs and not tables:
        raise DocumentExtractionError(
            "This PDF appears to be a scanned image without selectable text, and server-side OCR is unavailable on this host. Please upload a text-based PDF, DOCX, DOC, ODT, RTF, or TXT report.",
            code="scanned_pdf_no_ocr",
            status_code=422,
        )

    if not paragraphs and not tables:
        raise DocumentExtractionError(
            "No readable text or tabular content was found inside the uploaded PDF.",
            code="empty_document",
            status_code=400,
        )

    if scanned_pages:
        pages_str = ", ".join(str(p) for p in scanned_pages)
        msg = (
            f"PDF page(s) {pages_str} appear to be scanned images without selectable text and could not be read without OCR."
        )
        warnings.append(msg)
        unsupported_warnings.append(msg)

    if ocr_pages:
        pages_str = ", ".join(str(p) for p in ocr_pages)
        warnings.append(
            f"PDF page(s) {pages_str} were extracted via OCR; verify numbers and units against the original document."
        )

    docx_data = _build_extracted_data(
        ordered_blocks=ordered_blocks,
        paragraphs=paragraphs,
        tables=tables,
        section_count=page_count,
        has_images=has_images,
        unsupported_warnings=unsupported_warnings,
        page_prefixed_text="\n\n".join(full_page_chunks),
    )
    return NormalizedDocumentExtraction(
        source_format="pdf",
        document_data=docx_data,
        page_count=page_count,
        scanned_page_numbers=scanned_pages,
        document_metadata=doc_metadata,
        warnings=warnings,
        unsupported_content_warnings=unsupported_warnings,
    )


# ---------------------------------------------------------------------------
# 3. Unified Structured Text / Inline-Table / Metadata Reconstructor
# ---------------------------------------------------------------------------
_ORDERED_METADATA_LABELS = sorted(
    set(METADATA_KEY_MAP.keys()) | {"age/sex", "age / sex"},
    key=len,
    reverse=True,
)
_METADATA_TOKEN_RE = re.compile(
    r"(?:^|(?<=[\s|;]))((?:"
    + "|".join(re.escape(lbl) for lbl in _ORDERED_METADATA_LABELS)
    + r")\s*:)",
    re.IGNORECASE,
)

_MULTI_WORD_FLAGS = sorted(
    [tok for tok in FLAG_TOKENS if " " in tok or "-" in tok]
    + [
        "within normal limits",
        "within lab range",
        "not detected",
        "non-reactive",
        "non reactive",
    ],
    key=len,
    reverse=True,
)
_SINGLE_WORD_FLAGS = sorted(
    [tok for tok in FLAG_TOKENS if " " not in tok and "-" not in tok]
    + ["positive", "negative", "trace", "reactive", "present", "absent", "—", "–", "-", "--", "n/a"],
    key=len,
    reverse=True,
)
_RANGE_SPLIT_PREFIX_RE = re.compile(
    r"^\s*("
    r"(?:<=|>=|<>|[<>≤≥~])\s*[-+]?\d[\d,]*(?:\.\d+)?|"
    r"[-+]?\d[\d,]*(?:\.\d+)?\s*(?:[-–—]|\bto\b)\s*[-+]?\d[\d,]*(?:\.\d+)?|"
    r"(?:negative|positive|normal|trace|clear|nil)\b"
    r")\s+([A-Za-zµμ(].+)$",
    re.IGNORECASE,
)


def _split_concatenated_metadata_segments(text: str) -> list[str]:
    """Split concatenated 'Key: Value Key2: Value2' metadata lines cleanly without splitting tables."""
    cleaned = _clean_text(text)
    if not cleaned:
        return []

    # Avoid mangling pipe-delimited lab rows or normal prose sentences
    pipe_segs = [s.strip() for s in cleaned.split("|")] if "|" in cleaned else [cleaned]
    if len(pipe_segs) >= 3 and any(match_header_role(s) in {"parameter", "value", "unit", "reference_range"} for s in pipe_segs[:4]):
        return [cleaned]

    matches = list(_METADATA_TOKEN_RE.finditer(cleaned))
    if len(matches) < 2:
        return [cleaned]

    parts: list[str] = []
    prefix = cleaned[: matches[0].start(1)].strip(" |;")
    if prefix:
        parts.append(prefix)

    for idx, m in enumerate(matches):
        start = m.start(1)
        end = matches[idx + 1].start(1) if idx + 1 < len(matches) else len(cleaned)
        seg = cleaned[start:end].strip(" |;")
        if seg:
            parts.append(seg)
    return parts or [cleaned]


def _split_header_boundary_token(token: str) -> tuple[str, str] | None:
    """Split a merged '<HeaderRole> <FirstParameterName>' cell token using longest header prefix."""
    words = token.split()
    if len(words) < 2:
        return None
    for end_idx in range(len(words) - 1, 0, -1):
        prefix = " ".join(words[:end_idx])
        remainder = " ".join(words[end_idx:]).strip()
        if remainder and match_header_role(prefix) is not None and match_header_role(remainder) is None:
            return prefix, remainder
    return None


def _split_row_boundary_token(token: str, last_col_role: str | None) -> tuple[str, str] | None:
    """Split '<LastCellVal> <NextRowCol0>' deterministically using last column's clinical role."""
    stripped = token.strip()
    if not stripped:
        return None

    if last_col_role in {"result_flag", "flag", "remarks"} or last_col_role is None:
        lowered = stripped.lower()
        for flag_tok in _MULTI_WORD_FLAGS:
            if lowered.startswith(flag_tok + " "):
                rest = stripped[len(flag_tok) :].strip()
                if rest and re.search(r"[A-Za-z]", rest):
                    return stripped[: len(flag_tok)], rest
        for flag_tok in _SINGLE_WORD_FLAGS:
            if lowered.startswith(flag_tok + " "):
                rest = stripped[len(flag_tok) :].strip()
                if rest and re.search(r"[A-Za-z]", rest):
                    return stripped[: len(flag_tok)], rest
        if last_col_role == "reference_range":
            pass
        elif re.match(r"^(?:↑|↓)\s+[A-Za-z]", stripped):
            parts = stripped.split(None, 1)
            return parts[0], parts[1]

    if last_col_role == "reference_range":
        m = _RANGE_SPLIT_PREFIX_RE.match(stripped)
        if m:
            return m.group(1).strip(), m.group(2).strip()

    return None


def _try_reconstruct_inline_pipe_table(block_text: str) -> tuple[str | None, list[list[str]]] | None:
    """Reconstruct a multi-row table from flattened 'Heading Header | Col | ... Row1 | ... Row2' text."""
    if block_text.count("|") < 4:
        return None

    segs = [s.strip() for s in block_text.split("|")]
    if len(segs) < 5:
        return None

    # Find leading prefix before the first header role word in segs[0]
    first_seg = segs[0]
    first_words = first_seg.split()
    leading_prefix: str | None = None
    col0_hdr: str | None = None
    if match_header_role(first_seg) is not None:
        col0_hdr = first_seg
    else:
        for start_w in range(len(first_words) - 1, -1, -1):
            cand_hdr = " ".join(first_words[start_w:])
            if match_header_role(cand_hdr) is not None:
                col0_hdr = cand_hdr
                pref = " ".join(first_words[:start_w]).strip()
                leading_prefix = pref or None
                break

    if not col0_hdr:
        return None

    headers: list[str] = [col0_hdr]
    next_cell0: str | None = None
    scan_idx = 1

    while scan_idx < len(segs):
        tok = segs[scan_idx]
        if match_header_role(tok) is not None:
            headers.append(tok)
            scan_idx += 1
            continue
        split_hdr = _split_header_boundary_token(tok)
        if split_hdr is not None:
            headers.append(split_hdr[0])
            next_cell0 = split_hdr[1]
            scan_idx += 1
            break
        break

    num_cols = len(headers)
    if num_cols < 3:
        return None

    last_col_role = match_header_role(headers[-1])
    rows: list[list[str]] = [headers]

    while next_cell0 is not None or scan_idx < len(segs):
        if next_cell0 is not None:
            row_cells = [next_cell0]
            next_cell0 = None
            need_more = num_cols - 1
        else:
            row_cells = []
            need_more = num_cols

        if scan_idx + need_more - 1 >= len(segs):
            break

        for offset in range(need_more - 1):
            row_cells.append(segs[scan_idx + offset])
        boundary_tok = segs[scan_idx + need_more - 1]
        scan_idx += need_more

        if scan_idx >= len(segs):
            # Final row terminates cleanly at the end of segments
            row_cells.append(boundary_tok)
            rows.append(row_cells)
            break

        split_row = _split_row_boundary_token(boundary_tok, last_col_role)
        if split_row is None:
            # Abort reconstruction safely rather than forcing misaligned columns
            return None
        row_cells.append(split_row[0])
        next_cell0 = split_row[1]
        rows.append(row_cells)

    if len(rows) < 2:
        return None
    return leading_prefix, rows


def _reconstruct_blocks_from_text_lines(
    raw_lines: list[str],
    *,
    p_start: int = 0,
    t_start: int = 0,
    section_index: int = 0,
) -> tuple[
    list[ExtractedParagraphItem | ExtractedTableItem],
    list[ExtractedParagraphItem],
    list[ExtractedTableItem],
]:
    """
    Convert heterogeneous text lines (aligned line-per-row tables, wrapped/flattened pipe tables,
    concatenated metadata, and narrative lines) into unified ExtractedParagraphItem / ExtractedTableItem blocks.
    """
    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem] = []
    paragraphs: list[ExtractedParagraphItem] = []
    tables: list[ExtractedTableItem] = []
    p_idx = p_start
    t_idx = t_start

    def _emit_para(txt: str) -> None:
        nonlocal p_idx
        for expanded in _split_concatenated_metadata_segments(txt):
            cleaned = _clean_text(expanded)
            if cleaned:
                para = ExtractedParagraphItem(
                    paragraph_index=p_idx,
                    raw_text=cleaned,
                    section_index=section_index,
                )
                p_idx += 1
                paragraphs.append(para)
                ordered_blocks.append(para)

    def _emit_table(raw_rows: list[list[str]]) -> None:
        nonlocal t_idx
        if not raw_rows:
            return
        max_cols = max(len(r) for r in raw_rows)
        padded = [r + [""] * (max_cols - len(r)) for r in raw_rows]
        tbl = _make_table_item(t_idx, padded)
        if tbl is not None:
            t_idx += 1
            tables.append(tbl)
            ordered_blocks.append(tbl)

    def _is_pipe_separator_row(parts: list[str]) -> bool:
        non_empty = [p.strip() for p in parts if p.strip()]
        return bool(non_empty) and all(re.fullmatch(r":?-{2,}:?", p) for p in non_empty)

    def _split_pipe_cells(stripped: str) -> list[str]:
        # Strip outer pipes only when BOTH ends are bordered (Markdown style: | A | B | C |).
        # Otherwise keep trailing '|' so rows with an empty final column (e.g. INR | 1.1 | | 0.8-1.2 |)
        # preserve the exact column count matching their header row.
        inner = stripped[1:-1] if (stripped.startswith("|") and stripped.endswith("|") and len(stripped) >= 2) else stripped
        return [p.strip() for p in inner.split("|")]

    def _is_narrative_or_metadata_line(line: str) -> bool:
        s = line.strip()
        if not s:
            return True
        if re.match(
            r"^(?:note|notes|comment|comments|remark|remarks|impression|interpretation|summary|conclusion|"
            r"patient|name|age|sex|gender|dob|date|report\s+date|collected|sample|specimen|doctor|ref\.?\s*by|"
            r"physician|hospital|lab|laboratory|clinic|address|id|uhid|mrn|lab\s*no)\s*:",
            s,
            re.I,
        ):
            return True
        # Full sentence prose (starts uppercase, relatively long, ends with period)
        if len(s) >= 48 and s[0].isupper() and s.endswith(".") and not re.search(r"\d", s[:12]):
            return True
        return False

    def _split_line_row(line: str) -> tuple[str, list[str]] | None:
        stripped = line.strip()
        if not stripped:
            return None
        if "|" in stripped and stripped.count("|") >= 1:
            parts = _split_pipe_cells(stripped)
            if len(parts) >= 2:
                return "pipe", parts
        if "\t" in stripped:
            parts = [p.strip() for p in stripped.split("\t")]
            if len(parts) >= 2:
                return "tab", parts
        return None

    # Split into blank-line separated logical blocks first
    logical_groups: list[list[str]] = []
    cur_group: list[str] = []
    for raw in raw_lines:
        s = raw.rstrip("\r")
        if s.strip():
            cur_group.append(s)
        else:
            if cur_group:
                logical_groups.append(cur_group)
                cur_group = []
    if cur_group:
        logical_groups.append(cur_group)

    for group in logical_groups:
        idx = 0
        # Detect if the group is wrapped prose/flattened inline pipe table rather than line-by-line rows:
        row_infos = [_split_line_row(line) for line in group]
        pipe_infos = [r for r in row_infos if r is not None]
        has_excessive_single_line_pipes = any(
            line.count("|") >= 7 for line in group
        )
        delim_counts = [len(r[1]) for r in pipe_infos]
        header_row_info = next(
            (
                r
                for r in row_infos
                if r is not None
                and sum(1 for c in r[1] if match_header_role(c) is not None) >= 2
            ),
            None,
        )
        has_valid_header = header_row_info is not None
        header_cols = len(header_row_info[1]) if header_row_info is not None else 0
        is_uniform_line_table = (
            len(pipe_infos) >= 2
            and not has_excessive_single_line_pipes
            and len(set(delim_counts)) == 1
            and (
                has_valid_header
                or (
                    len(pipe_infos) == len(group)
                    and all(len(c) <= 64 for r in pipe_infos for c in r[1])
                )
            )
        )
        # Support real lab tables with missing optional trailing columns when anchored by a verified header row
        is_header_anchored_table = (
            has_valid_header
            and len(pipe_infos) >= 2
            and not has_excessive_single_line_pipes
            and header_cols >= 2
            and all(2 <= len(r[1]) <= header_cols + 1 for r in pipe_infos if not _is_pipe_separator_row(r[1]))
        )

        if is_uniform_line_table or is_header_anchored_table:
            while idx < len(group):
                r_info = row_infos[idx]
                if r_info is not None and not _is_pipe_separator_row(r_info[1]):
                    delim, first_parts = r_info
                    block_rows = [first_parts]
                    look = idx + 1
                    while look < len(group):
                        nxt_info = row_infos[look]
                        if nxt_info is not None and nxt_info[0] == delim:
                            if _is_pipe_separator_row(nxt_info[1]):
                                look += 1
                                continue
                            block_rows.append(nxt_info[1])
                            look += 1
                        elif (
                            nxt_info is None
                            and len(block_rows) >= 2
                            and not _is_narrative_or_metadata_line(group[look])
                            and sum(1 for c in block_rows[-1] if c.strip()) >= 1
                        ):
                            # Soft-wrapped continuation line belonging to the previous table row
                            cont = _clean_text(group[look])
                            if cont:
                                # Append to reference/flag or last non-empty column safely
                                target_col = len(block_rows[-1]) - 1
                                for ci in range(len(block_rows[-1]) - 1, -1, -1):
                                    if block_rows[-1][ci].strip():
                                        target_col = ci
                                        break
                                block_rows[-1][target_col] = f"{block_rows[-1][target_col]} {cont}".strip()
                            look += 1
                        else:
                            break
                    if len(block_rows) >= 2:
                        _emit_table(block_rows)
                        idx = look
                        continue
                _emit_para(group[idx])
                idx += 1
            continue

        # Check if joining soft-wrapped lines within this blank-line group yields an inline pipe table!
        joined_block = " ".join(_clean_text(line) for line in group if _clean_text(line))
        inline_res = _try_reconstruct_inline_pipe_table(joined_block)
        if inline_res is not None:
            leading_heading, reconstructed_rows = inline_res
            if leading_heading:
                _emit_para(leading_heading)
            _emit_table(reconstructed_rows)
            continue

        # Check if joining wrapped metadata lines yields >= 2 metadata key:value pairs cleanly
        # while stopping cleanly before section headings or non-metadata lines.
        for line in group:
            _emit_para(line)

    return ordered_blocks, paragraphs, tables


def _parse_delimited_text_stream(text: str) -> ExtractedDocxData:
    raw_lines = [line.rstrip("\r") for line in text.splitlines()]
    ordered_blocks, paragraphs, tables = _reconstruct_blocks_from_text_lines(raw_lines)
    return _build_extracted_data(
        ordered_blocks=ordered_blocks,
        paragraphs=paragraphs,
        tables=tables,
        section_count=1,
    )


def _reconstruct_paragraph_and_table_stream(
    raw_blocks: list[ExtractedParagraphItem | ExtractedTableItem],
) -> ExtractedDocxData:
    """
    Upgrade extracted block streams (from RTF, ODT, DOC-HTML) where paragraph boundaries are
    already distinct: expand inline flattened pipe tables per paragraph and group consecutive
    aligned pipe/tab-delimited rows into structured TableItems without fusing unrelated headings.
    """
    final_ordered: list[ExtractedParagraphItem | ExtractedTableItem] = []
    final_paras: list[ExtractedParagraphItem] = []
    final_tables: list[ExtractedTableItem] = []

    def _add_para(txt: str, sec_idx: int = 0) -> None:
        for expanded in _split_concatenated_metadata_segments(txt):
            cleaned = _clean_text(expanded)
            if cleaned:
                para = ExtractedParagraphItem(
                    paragraph_index=len(final_paras),
                    raw_text=cleaned,
                    section_index=sec_idx,
                )
                final_paras.append(para)
                final_ordered.append(para)

    def _add_table(raw_rows: list[list[str]]) -> None:
        if not raw_rows:
            return
        max_cols = max(len(r) for r in raw_rows)
        padded = [r + [""] * (max_cols - len(r)) for r in raw_rows]
        tbl = _make_table_item(len(final_tables), padded)
        if tbl is not None:
            final_tables.append(tbl)
            final_ordered.append(tbl)

    def _split_row(line: str) -> tuple[str, list[str]] | None:
        stripped = line.strip()
        if not stripped:
            return None
        if "|" in stripped and stripped.count("|") >= 2:
            parts = [p.strip() for p in stripped.strip("|").split("|")]
            if len(parts) >= 2:
                return "pipe", parts
        if "\t" in stripped:
            parts = [p.strip() for p in stripped.split("\t")]
            if len(parts) >= 2:
                return "tab", parts
        return None

    idx = 0
    total = len(raw_blocks)
    while idx < total:
        blk = raw_blocks[idx]
        if isinstance(blk, ExtractedTableItem):
            re_tbl = ExtractedTableItem(table_index=len(final_tables), rows=blk.rows)
            final_tables.append(re_tbl)
            final_ordered.append(re_tbl)
            idx += 1
            continue

        text = blk.raw_text
        # 1. Check if this single paragraph itself contains a flattened inline multi-row pipe table
        inline_res = _try_reconstruct_inline_pipe_table(text)
        if inline_res is not None:
            leading_heading, reconstructed_rows = inline_res
            if leading_heading:
                _add_para(leading_heading, blk.section_index)
            _add_table(reconstructed_rows)
            idx += 1
            continue

        # 2. Check consecutive pipe/tab delimited paragraphs forming a table
        r_info = _split_row(text)
        if r_info is not None:
            delim, first_parts = r_info
            # Look ahead only while next block is a paragraph using same delimiter and single-row shape
            block_rows = [first_parts]
            look = idx + 1
            while look < total and isinstance(raw_blocks[look], ExtractedParagraphItem):
                nxt_txt = raw_blocks[look].raw_text
                if _try_reconstruct_inline_pipe_table(nxt_txt) is not None:
                    break
                nxt_info = _split_row(nxt_txt)
                if nxt_info is not None and nxt_info[0] == delim:
                    block_rows.append(nxt_info[1])
                    look += 1
                else:
                    break
            if len(block_rows) >= 2:
                _add_table(block_rows)
                idx = look
                continue

        _add_para(text, blk.section_index)
        idx += 1

    return _build_extracted_data(
        ordered_blocks=final_ordered,
        paragraphs=final_paras,
        tables=final_tables,
        section_count=1,
    )


def _extract_txt_adapter(file_bytes: bytes) -> NormalizedDocumentExtraction:
    # Reject obvious binary formats disguised with .txt
    if (
        file_bytes.startswith(_ZIP_MAGIC)
        or file_bytes.startswith(_OLE2_MAGIC)
        or file_bytes.startswith(b"%PDF-")
        or any(file_bytes.startswith(m) for m in _IMAGE_MAGICS)
    ):
        raise DocumentExtractionError(
            "Invalid TXT file. Binary document content was detected inside a .txt upload.",
            code="invalid_signature",
            status_code=400,
        )

    is_utf16 = file_bytes.startswith((b"\xff\xfe", b"\xfe\xff"))
    if not is_utf16 and b"\x00" in file_bytes:
        raise DocumentExtractionError(
            "Invalid TXT file. Null binary bytes were detected.",
            code="invalid_signature",
            status_code=400,
        )

    decoded: str | None = None
    encodings = ("utf-16", "utf-8-sig", "utf-8", "cp1252", "latin-1") if is_utf16 else ("utf-8-sig", "utf-8", "cp1252", "latin-1")
    for enc in encodings:
        try:
            decoded = file_bytes.decode(enc)
            break
        except UnicodeDecodeError:
            continue

    if decoded is None or not decoded.strip():
        raise DocumentExtractionError(
            "The uploaded TXT file contains no readable text.",
            code="empty_document",
            status_code=400,
        )

    if decoded.lstrip().startswith("{\\rtf"):
        return _extract_rtf_adapter(file_bytes)

    docx_data = _parse_delimited_text_stream(decoded)
    return NormalizedDocumentExtraction(
        source_format="txt",
        document_data=docx_data,
        page_count=1,
    )


# ---------------------------------------------------------------------------
# 4. RTF Adapter (pure Python streaming parser supporting tables & Unicode)
# ---------------------------------------------------------------------------
_RTF_SKIP_DESTINATIONS = frozenset(
    {
        "fonttbl",
        "colortbl",
        "stylesheet",
        "info",
        "pict",
        "object",
        "objdata",
        "datastore",
        "themedata",
        "colorschememapping",
        "latentstyles",
        "xmlnstbl",
        "rsidtbl",
        "listtable",
        "listoverridetable",
        "revtbl",
        "fldinst",
    }
)


def _decode_rtf_to_blocks(
    rtf_bytes: bytes,
) -> tuple[list[ExtractedParagraphItem | ExtractedTableItem], list[ExtractedParagraphItem], list[ExtractedTableItem]]:
    text = rtf_bytes.decode("latin-1", errors="ignore")
    n = len(text)
    i = 0

    stack: list[dict[str, Any]] = [{"uc": 1, "skip": False}]
    skip_chars = 0

    current_buf: list[str] = []
    current_row_cells: list[str] = []
    pending_table_rows: list[list[str]] = []
    in_table_cell = False

    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem] = []
    paragraphs: list[ExtractedParagraphItem] = []
    tables: list[ExtractedTableItem] = []
    p_idx = 0
    t_idx = 0

    def _flush_table_if_any() -> None:
        nonlocal t_idx, pending_table_rows
        if pending_table_rows:
            max_cols = max(len(r) for r in pending_table_rows)
            padded = [r + [""] * (max_cols - len(r)) for r in pending_table_rows]
            tbl = _make_table_item(t_idx, padded)
            if tbl is not None:
                t_idx += 1
                tables.append(tbl)
                ordered_blocks.append(tbl)
            pending_table_rows = []

    def _flush_paragraph() -> None:
        nonlocal p_idx
        txt = _clean_text("".join(current_buf))
        current_buf.clear()
        if txt:
            _flush_table_if_any()
            para = ExtractedParagraphItem(
                paragraph_index=p_idx,
                raw_text=txt,
                section_index=0,
            )
            p_idx += 1
            paragraphs.append(para)
            ordered_blocks.append(para)

    while i < n:
        ch = text[i]
        if ch == "{":
            parent = stack[-1]
            stack.append({"uc": parent["uc"], "skip": parent["skip"]})
            i += 1
        elif ch == "}":
            if len(stack) > 1:
                stack.pop()
            i += 1
        elif ch == "\\":
            i += 1
            if i >= n:
                break
            nxt = text[i]
            if nxt in {"\\", "{", "}"}:
                if not stack[-1]["skip"]:
                    if skip_chars > 0:
                        skip_chars -= 1
                    else:
                        current_buf.append(nxt)
                i += 1
            elif nxt == "*":
                stack[-1]["skip"] = True
                i += 1
            elif nxt in {"\r", "\n"}:
                if not stack[-1]["skip"]:
                    if not in_table_cell:
                        _flush_paragraph()
                    else:
                        current_buf.append(" ")
                i += 1
            elif nxt == "~":
                if not stack[-1]["skip"]:
                    current_buf.append(" ")
                i += 1
            elif nxt in {"-", "_"}:
                if not stack[-1]["skip"]:
                    current_buf.append("-")
                i += 1
            elif nxt == "'":
                hex_part = text[i + 1 : i + 3]
                if len(hex_part) == 2 and all(c in "0123456789abcdefABCDEF" for c in hex_part):
                    if not stack[-1]["skip"]:
                        if skip_chars > 0:
                            skip_chars -= 1
                        else:
                            current_buf.append(bytes([int(hex_part, 16)]).decode("cp1252", errors="replace"))
                    i += 3
                else:
                    i += 1
            elif nxt.isalpha():
                word_start = i
                while i < n and text[i].isalpha():
                    i += 1
                word = text[word_start:i]
                param: int | None = None
                sign = 1
                if i < n and (text[i] == "-" or text[i].isdigit()):
                    if text[i] == "-":
                        sign = -1
                        i += 1
                    digits_start = i
                    while i < n and text[i].isdigit():
                        i += 1
                    if i > digits_start:
                        param = sign * int(text[digits_start:i])
                if i < n and text[i] == " ":
                    i += 1

                if word in _RTF_SKIP_DESTINATIONS:
                    stack[-1]["skip"] = True
                elif word == "uc" and param is not None:
                    stack[-1]["uc"] = max(0, param)
                elif not stack[-1]["skip"]:
                    if word == "u" and param is not None:
                        codepoint = param if param >= 0 else 65536 + param
                        try:
                            current_buf.append(chr(codepoint))
                        except ValueError:
                            pass
                        skip_chars = stack[-1]["uc"]
                    elif word == "trowd":
                        _flush_paragraph()
                        in_table_cell = True
                    elif word == "cell":
                        in_table_cell = True
                        current_row_cells.append(_clean_text("".join(current_buf)))
                        current_buf.clear()
                    elif word == "row":
                        if current_buf:
                            current_row_cells.append(_clean_text("".join(current_buf)))
                            current_buf.clear()
                        if any(current_row_cells):
                            pending_table_rows.append(list(current_row_cells))
                        current_row_cells.clear()
                        in_table_cell = False
                    elif word in {"par", "line"}:
                        if in_table_cell:
                            current_buf.append(" ")
                        else:
                            _flush_paragraph()
                    elif word == "tab":
                        current_buf.append("\t")
                    elif word in {"emdash", "endash"}:
                        current_buf.append("–")
            else:
                i += 1
        elif ch in {"\r", "\n"}:
            i += 1
        else:
            if not stack[-1]["skip"]:
                if skip_chars > 0:
                    skip_chars -= 1
                else:
                    current_buf.append(ch)
            i += 1

    if current_row_cells or current_buf:
        if in_table_cell and (current_row_cells or current_buf):
            if current_buf:
                current_row_cells.append(_clean_text("".join(current_buf)))
                current_buf.clear()
            if any(current_row_cells):
                pending_table_rows.append(list(current_row_cells))
            current_row_cells.clear()
        else:
            _flush_paragraph()
    _flush_table_if_any()
    return ordered_blocks, paragraphs, tables


def _extract_rtf_adapter(file_bytes: bytes) -> NormalizedDocumentExtraction:
    if not file_bytes.lstrip().startswith(b"{\\rtf"):
        raise DocumentExtractionError(
            "Invalid RTF file. File content does not start with an RTF header ({\\rtf).",
            code="invalid_signature",
            status_code=400,
        )

    ordered_blocks, paragraphs, tables = _decode_rtf_to_blocks(file_bytes)
    if not paragraphs and not tables:
        raise DocumentExtractionError(
            "The uploaded RTF file contains no readable text.",
            code="empty_document",
            status_code=400,
        )

    if tables:
        docx_data = _reconstruct_paragraph_and_table_stream(ordered_blocks)
    else:
        # Handle contiguous pipe/tab rows or flattened inline tables across RTF paragraphs
        docx_data = _reconstruct_paragraph_and_table_stream(ordered_blocks)
    return NormalizedDocumentExtraction(
        source_format="rtf",
        document_data=docx_data,
        page_count=1,
    )


# ---------------------------------------------------------------------------
# 5. ODT Adapter (ZIP security + XXE-safe lxml on content.xml & meta.xml)
# ---------------------------------------------------------------------------
_ODT_TEXT_NS = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
_ODT_TABLE_NS = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
_ODT_OFFICE_NS = "urn:oasis:names:tc:opendocument:xmlns:office:1.0"
_DC_NS = "http://purl.org/dc/elements/1.1/"
_ODT_META_NS = "urn:oasis:names:tc:opendocument:xmlns:meta:1.0"


def _extract_odt_element_text(el: Any) -> str:
    parts: list[str] = []

    def _walk(node: Any) -> None:
        tag = node.tag if isinstance(node.tag, str) else ""
        if tag == f"{{{_ODT_TEXT_NS}}}s":
            count = int(node.attrib.get(f"{{{_ODT_TEXT_NS}}}c", "1"))
            parts.append(" " * max(1, min(count, 20)))
        elif tag == f"{{{_ODT_TEXT_NS}}}tab":
            parts.append("\t")
        elif tag == f"{{{_ODT_TEXT_NS}}}line-break":
            parts.append(" ")
        if node.text:
            parts.append(node.text)
        for child in node:
            _walk(child)
            if child.tail:
                parts.append(child.tail)

    _walk(el)
    return _clean_text("".join(parts))


def _extract_odt_adapter(file_bytes: bytes) -> NormalizedDocumentExtraction:
    validate_zip_archive_security(file_bytes, format_label="ODT")

    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes), "r") as archive:
            names = set(archive.namelist())
            if "content.xml" not in names:
                raise DocumentExtractionError(
                    "Invalid ODT structure. Required OpenDocument content.xml is missing.",
                    code="corrupted_file",
                    status_code=400,
                )
            bad = archive.testzip()
            if bad is not None:
                raise DocumentExtractionError(
                    f"Corrupted ODT archive detected (CRC failure on {bad}).",
                    code="corrupted_file",
                    status_code=400,
                )
            if "mimetype" in names:
                mime_val = archive.read("mimetype").decode("utf-8", errors="ignore").strip()
                if mime_val and "opendocument.text" not in mime_val:
                    raise DocumentExtractionError(
                        "Uploaded archive is not an OpenDocument Text (.odt) file.",
                        code="invalid_signature",
                        status_code=400,
                    )
            content_bytes = archive.read("content.xml")
            meta_bytes = archive.read("meta.xml") if "meta.xml" in names else None
    except DocumentExtractionError:
        raise
    except (zipfile.BadZipFile, OSError, KeyError) as exc:
        raise DocumentExtractionError(
            "Corrupted or unreadable ODT archive.",
            code="corrupted_file",
            status_code=400,
        ) from exc

    doc_metadata: dict[str, str] = {}
    if meta_bytes:
        try:
            meta_root = etree.fromstring(meta_bytes, parser=_SAFE_XML_PARSER)
            title_el = meta_root.find(f".//{{{_DC_NS}}}title")
            if title_el is not None and title_el.text:
                doc_metadata["document_title"] = _clean_text(title_el.text)
            _ = _ODT_META_NS
        except etree.XMLSyntaxError:
            pass

    try:
        content_root = etree.fromstring(content_bytes, parser=_SAFE_XML_PARSER)
    except etree.XMLSyntaxError as exc:
        raise DocumentExtractionError(
            "Corrupted ODT content.xml markup.",
            code="corrupted_file",
            status_code=400,
        ) from exc

    office_text = content_root.find(f".//{{{_ODT_OFFICE_NS}}}body/{{{_ODT_OFFICE_NS}}}text")
    if office_text is None:
        raise DocumentExtractionError(
            "Invalid ODT structure. OpenDocument text body was not found.",
            code="corrupted_file",
            status_code=400,
        )

    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem] = []
    paragraphs: list[ExtractedParagraphItem] = []
    tables: list[ExtractedTableItem] = []
    p_idx = 0
    t_idx = 0

    def _walk_odt_node(node: Any) -> None:
        nonlocal p_idx, t_idx
        for child in node:
            tag = child.tag if isinstance(child.tag, str) else ""
            if tag in {f"{{{_ODT_TEXT_NS}}}p", f"{{{_ODT_TEXT_NS}}}h"}:
                txt = _extract_odt_element_text(child)
                if txt:
                    para = ExtractedParagraphItem(
                        paragraph_index=p_idx,
                        raw_text=txt,
                        section_index=0,
                    )
                    p_idx += 1
                    paragraphs.append(para)
                    ordered_blocks.append(para)
            elif tag == f"{{{_ODT_TABLE_NS}}}table":
                raw_rows: list[list[str]] = []
                spans_grid: list[list[int]] = []
                for row_el in child.findall(f".//{{{_ODT_TABLE_NS}}}table-row"):
                    row_vals: list[str] = []
                    row_spans: list[int] = []
                    for cell_el in row_el:
                        ctag = cell_el.tag if isinstance(cell_el.tag, str) else ""
                        if ctag == f"{{{_ODT_TABLE_NS}}}table-cell":
                            cell_ps = [
                                _extract_odt_element_text(p_el)
                                for p_el in cell_el.findall(f".//{{{_ODT_TEXT_NS}}}p")
                            ]
                            cell_txt = " ".join(x for x in cell_ps if x)
                            span = int(
                                cell_el.attrib.get(
                                    f"{{{_ODT_TABLE_NS}}}number-columns-spanned", "1"
                                )
                            )
                            repeat = int(
                                cell_el.attrib.get(
                                    f"{{{_ODT_TABLE_NS}}}number-columns-repeated", "1"
                                )
                            )
                            repeat = min(max(1, repeat), 12) if cell_txt else 1
                            for _ in range(repeat):
                                row_vals.append(cell_txt)
                                row_spans.append(max(1, span))
                    if any(v for v in row_vals):
                        raw_rows.append(row_vals)
                        spans_grid.append(row_spans)
                tbl = _make_table_item(t_idx, raw_rows, spans_grid)
                if tbl is not None:
                    t_idx += 1
                    tables.append(tbl)
                    ordered_blocks.append(tbl)
            elif tag == f"{{{_ODT_TEXT_NS}}}section":
                _walk_odt_node(child)

    _walk_odt_node(office_text)

    if not paragraphs and not tables:
        raise DocumentExtractionError(
            "The uploaded ODT document contains no readable text or tables.",
            code="empty_document",
            status_code=400,
        )

    docx_data = _reconstruct_paragraph_and_table_stream(ordered_blocks)
    return NormalizedDocumentExtraction(
        source_format="odt",
        document_data=docx_data,
        page_count=1,
        document_metadata=doc_metadata,
    )


# ---------------------------------------------------------------------------
# 6. Legacy DOC Adapter (OLE2 verification + safe system textutil/soffice HTML)
# ---------------------------------------------------------------------------
def _parse_html_document_to_blocks(html_text: str) -> ExtractedDocxData:
    doc = lxml_html.fromstring(html_text)
    body = doc.find("body")
    root = body if body is not None else doc

    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem] = []
    paragraphs: list[ExtractedParagraphItem] = []
    tables: list[ExtractedTableItem] = []
    p_idx = 0
    t_idx = 0

    def _walk_html(container: Any) -> None:
        nonlocal p_idx, t_idx
        for child in container:
            tag = (child.tag or "").lower() if isinstance(child.tag, str) else ""
            if tag == "table":
                raw_rows: list[list[str]] = []
                spans_grid: list[list[int]] = []
                for tr in child.findall(".//tr"):
                    row_vals: list[str] = []
                    row_spans: list[int] = []
                    for cell in tr:
                        ctag = (cell.tag or "").lower() if isinstance(cell.tag, str) else ""
                        if ctag in {"td", "th"}:
                            txt = _clean_text(" ".join(cell.itertext()))
                            try:
                                span = int(cell.attrib.get("colspan", "1"))
                            except ValueError:
                                span = 1
                            row_vals.append(txt)
                            row_spans.append(max(1, span))
                    if any(v for v in row_vals):
                        raw_rows.append(row_vals)
                        spans_grid.append(row_spans)
                tbl = _make_table_item(t_idx, raw_rows, spans_grid)
                if tbl is not None:
                    t_idx += 1
                    tables.append(tbl)
                    ordered_blocks.append(tbl)
            elif tag in {"div", "section", "article", "main", "header", "footer"}:
                if any(
                    isinstance(gc.tag, str) and gc.tag.lower() in {"table", "p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6"}
                    for gc in child
                ):
                    _walk_html(child)
                else:
                    txt = _clean_text(" ".join(child.itertext()))
                    if txt:
                        para = ExtractedParagraphItem(
                            paragraph_index=p_idx,
                            raw_text=txt,
                            section_index=0,
                        )
                        p_idx += 1
                        paragraphs.append(para)
                        ordered_blocks.append(para)
            elif tag in {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li"}:
                txt = _clean_text(" ".join(child.itertext()))
                if txt:
                    para = ExtractedParagraphItem(
                        paragraph_index=p_idx,
                        raw_text=txt,
                        section_index=0,
                    )
                    p_idx += 1
                    paragraphs.append(para)
                    ordered_blocks.append(para)

    _walk_html(root)
    return _reconstruct_paragraph_and_table_stream(ordered_blocks)


def _extract_doc_adapter(file_bytes: bytes) -> NormalizedDocumentExtraction:
    if not file_bytes:
        raise DocumentExtractionError(
            "The uploaded .doc file is empty (0 bytes).",
            code="empty_document",
            status_code=400,
        )

    # Reject disguised non-DOC payloads safely
    if file_bytes.startswith(_ZIP_MAGIC):
        raise DocumentExtractionError(
            "Invalid .doc file: this appears to be a compressed .docx archive renamed to .doc.",
            code="invalid_signature",
            status_code=400,
        )
    if file_bytes.startswith(b"%PDF-") or any(file_bytes.startswith(m) for m in _IMAGE_MAGICS):
        raise DocumentExtractionError(
            "Invalid .doc file. File signature does not match a Microsoft Word document.",
            code="invalid_signature",
            status_code=400,
        )

    # Handle RTF-formatted documents saved with .doc extension safely
    if file_bytes.lstrip().startswith(b"{\\rtf"):
        res = _extract_rtf_adapter(file_bytes)
        return NormalizedDocumentExtraction(
            source_format="doc",
            document_data=res.document_data,
            page_count=res.page_count,
            warnings=["Legacy .doc file contained RTF content and was parsed cleanly via the RTF adapter."],
        )

    if not file_bytes.startswith(_OLE2_MAGIC):
        raise DocumentExtractionError(
            "Invalid legacy .doc file. File signature does not match an OLE2 Word (.doc) binary.",
            code="invalid_signature",
            status_code=400,
        )

    textutil_path = shutil.which("/usr/bin/textutil") or shutil.which("textutil")
    soffice_path = shutil.which("soffice")
    if not textutil_path and not soffice_path:
        raise DocumentExtractionError(
            "Legacy binary .doc extraction requires a system document converter not installed on this server. Please save the report as .docx, .pdf, .odt, .rtf, or .txt.",
            code="tool_unavailable",
            status_code=422,
        )

    tmp_dir = tempfile.mkdtemp(prefix="hermeneus_doc_")
    tmp_doc = os.path.join(tmp_dir, "report.doc")
    try:
        with open(tmp_doc, "wb") as fh:
            fh.write(file_bytes)
        os.chmod(tmp_doc, 0o600)

        if textutil_path:
            proc = subprocess.run(
                [
                    textutil_path,
                    "-convert",
                    "html",
                    "-stdout",
                    "-noload",
                    "-nostore",
                    "-format",
                    "doc",
                    tmp_doc,
                ],
                capture_output=True,
                timeout=DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
                check=False,
            )
            if proc.returncode != 0 or not proc.stdout:
                raise DocumentExtractionError(
                    "Corrupted or encrypted legacy .doc file could not be converted.",
                    code="corrupted_file",
                    status_code=400,
                )
            html_out = proc.stdout.decode("utf-8", errors="replace")
        else:
            assert soffice_path is not None
            proc = subprocess.run(
                [
                    soffice_path,
                    "--headless",
                    "--norestore",
                    "--convert-to",
                    "html",
                    "--outdir",
                    tmp_dir,
                    tmp_doc,
                ],
                capture_output=True,
                timeout=DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
                check=False,
            )
            html_file = os.path.join(tmp_dir, "report.html")
            if proc.returncode != 0 or not os.path.isfile(html_file):
                raise DocumentExtractionError(
                    "Corrupted or unsupported legacy .doc file.",
                    code="corrupted_file",
                    status_code=400,
                )
            with open(html_file, "r", encoding="utf-8", errors="replace") as hf:
                html_out = hf.read()

        docx_data = _parse_html_document_to_blocks(html_out)
        if not docx_data.paragraphs and not docx_data.tables:
            raise DocumentExtractionError(
                "No readable text or tables were extracted from the uploaded .doc file.",
                code="empty_document",
                status_code=400,
            )
        return NormalizedDocumentExtraction(
            source_format="doc",
            document_data=docx_data,
            page_count=1,
        )
    except subprocess.TimeoutExpired as exc:
        raise DocumentExtractionError(
            "Processing the legacy .doc file timed out.",
            code="processing_timeout",
            status_code=408,
        ) from exc
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# Image Validation Adapter (No OCR in this phase)
# ---------------------------------------------------------------------------
def _make_image_adapter(ext: str):
    def _adapter(file_bytes: bytes) -> NormalizedDocumentExtraction:
        try:
            detected_format, width, height = validate_image_security(file_bytes, ext)
        except ValueError as exc:
            raise DocumentExtractionError(
                str(exc),
                code="invalid_image",
                status_code=400,
            ) from exc

        notice = (
            f"{detected_format} image validated ({width}x{height} px). "
            "OCR text extraction is not yet enabled, so no medical parameters were extracted."
        )
        docx_data = _build_extracted_data(
            ordered_blocks=[],
            paragraphs=[],
            tables=[],
            section_count=1,
            has_images=True,
            unsupported_warnings=[notice],
            page_prefixed_text="",
        )
        return NormalizedDocumentExtraction(
            source_format=ext.lstrip("."),
            document_data=docx_data,
            page_count=1,
            warnings=[notice],
            unsupported_content_warnings=[notice],
        )

    return _adapter


# ---------------------------------------------------------------------------
# Unified Dispatcher
# ---------------------------------------------------------------------------
_FORMAT_ADAPTERS = {
    ".docx": _extract_docx_adapter,
    ".pdf": _extract_pdf_adapter,
    ".doc": _extract_doc_adapter,
    ".txt": _extract_txt_adapter,
    ".rtf": _extract_rtf_adapter,
    ".odt": _extract_odt_adapter,
    ".jpg": _make_image_adapter(".jpg"),
    ".jpeg": _make_image_adapter(".jpeg"),
    ".png": _make_image_adapter(".png"),
}


def extract_document_by_format(
    file_bytes: bytes,
    extension: str,
) -> NormalizedDocumentExtraction:
    """Validate and extract normalized structured blocks from any supported document format."""
    if not file_bytes:
        raise DocumentExtractionError(
            "The uploaded file is empty (0 bytes).",
            code="empty_document",
            status_code=400,
        )

    ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
    adapter = _FORMAT_ADAPTERS.get(ext)
    if adapter is None:
        raise DocumentExtractionError(
            f"Unsupported file format ({ext}). Accepted formats: PDF, DOCX, DOC, TXT, RTF, ODT, JPG, JPEG, PNG.",
            code="unsupported_format",
            status_code=400,
        )

    try:
        return adapter(file_bytes)
    except InvalidDocxError as exc:
        # Preserve exact InvalidDocxError exception text for backwards compatibility
        raise DocumentExtractionError(
            str(exc),
            code="corrupted_file",
            status_code=400,
        ) from exc
