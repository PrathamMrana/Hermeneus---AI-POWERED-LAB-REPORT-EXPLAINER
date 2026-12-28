"""In-memory DOCX validation and structure-preserving traversal using python-docx."""

from dataclasses import dataclass, field
import io
import logging
import zipfile
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table
from docx.text.paragraph import Paragraph

logger = logging.getLogger("hermeneus.extraction")


class InvalidDocxError(Exception):
    """Raised when uploaded bytes are not a valid, readable .docx archive."""


@dataclass(slots=True)
class ExtractedParagraphItem:
    paragraph_index: int
    raw_text: str
    style_name: str | None = None
    section_index: int = 0
    is_textbox: bool = False


@dataclass(slots=True)
class ExtractedTableCell:
    row_index: int
    cell_index: int
    col_span: int
    raw_text: str
    is_vertically_merged_continuation: bool = False


@dataclass(slots=True)
class ExtractedTableItem:
    table_index: int
    rows: list[list[ExtractedTableCell]]
    is_nested: bool = False
    is_textbox: bool = False
    parent_table_index: int | None = None
    parent_row_index: int | None = None
    parent_cell_index: int | None = None


@dataclass(slots=True)
class ExtractedHeaderFooterItem:
    kind: str  # "header" | "footer"
    section_index: int
    variant: str  # "primary" | "first_page" | "even_page"
    paragraphs: list[str] = field(default_factory=list)
    tables: list[list[list[str]]] = field(default_factory=list)


@dataclass(slots=True)
class ExtractedDocxData:
    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem]
    paragraphs: list[ExtractedParagraphItem]
    tables: list[ExtractedTableItem]
    headers_footers: list[ExtractedHeaderFooterItem]
    extracted_text: str
    section_count: int
    nested_table_count: int
    has_text_boxes: bool
    text_box_count: int
    has_embedded_objects: bool
    has_images: bool
    unsupported_content_warnings: list[str]


def validate_docx_bytes(file_bytes: bytes) -> None:
    """Validate that raw bytes represent a non-empty, structurally valid .docx ZIP archive."""
    if not file_bytes:
        raise InvalidDocxError("The uploaded file is empty (0 bytes).")

    buffer = io.BytesIO(file_bytes)
    if not zipfile.is_zipfile(buffer):
        raise InvalidDocxError(
            "Invalid DOCX file. The file content is not a valid Word (.docx) archive."
        )

    buffer.seek(0)
    try:
        with zipfile.ZipFile(buffer, "r") as archive:
            names = set(archive.namelist())
            if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                raise InvalidDocxError(
                    "Invalid DOCX structure. Required Word document entries are missing."
                )
            bad_member = archive.testzip()
            if bad_member is not None:
                raise InvalidDocxError(
                    f"Corrupted DOCX archive detected (failed CRC check on {bad_member})."
                )
    except InvalidDocxError:
        raise
    except (zipfile.BadZipFile, OSError, ValueError) as exc:
        raise InvalidDocxError(
            "Corrupted or unreadable DOCX archive."
        ) from exc


def _extract_cell_paragraph_texts(cell, doc: Document) -> list[str]:
    """Extract paragraph strings inside a table cell, including wrapped <w:sdt> controls."""
    texts: list[str] = []
    for elem in _iter_ordered_block_elements(cell._tc):
        if elem.tag.endswith("}p"):
            para = Paragraph(elem, doc)
            if _collect_active_txbx_contents(elem):
                p_txt = _extract_direct_paragraph_text(elem)
            else:
                p_txt = para.text
            if p_txt.strip():
                texts.append(p_txt.strip())
    return texts


def _extract_table_recursive(
    tbl: Table,
    doc: Document,
    table_counter: list[int],
    all_tables: list[ExtractedTableItem],
    ordered_lines: list[str],
    is_nested: bool = False,
    is_textbox: bool = False,
    parent_table_index: int | None = None,
    parent_row_index: int | None = None,
    parent_cell_index: int | None = None,
) -> ExtractedTableItem:
    current_table_index = table_counter[0]
    table_counter[0] += 1

    parsed_rows: list[list[ExtractedTableCell]] = []
    w_ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

    for r_idx, row in enumerate(tbl.rows):
        row_cells: list[ExtractedTableCell] = []
        raw_row_cells = list(row.cells)
        seen_tc_ids: set[int] = set()
        tc_occurrences: dict[int, int] = {}

        grid_before = 0
        tr_pr = row._tr.find(f"{w_ns}trPr")
        if tr_pr is not None:
            gb_el = tr_pr.find(f"{w_ns}gridBefore")
            if gb_el is not None:
                gb_val = gb_el.get(f"{w_ns}val")
                if gb_val and gb_val.isdigit():
                    grid_before = int(gb_val)

        for cell in raw_row_cells:
            tc_id = id(cell._tc)
            tc_occurrences[tc_id] = tc_occurrences.get(tc_id, 0) + 1

        for c_idx, cell in enumerate(raw_row_cells):
            tc_id = id(cell._tc)
            if tc_id in seen_tc_ids:
                continue
            seen_tc_ids.add(tc_id)

            effective_col_idx = c_idx + grid_before

            # Inspect XML gridSpan and vertical merge continuation flags
            v_merge = None
            xml_grid_span = 1
            tc_pr = cell._tc.tcPr
            if tc_pr is not None:
                for el in tc_pr:
                    if el.tag.endswith("}vMerge"):
                        v_merge = el.get(f"{w_ns}val")
                        if v_merge is None:
                            v_merge = "continue"
                    elif el.tag.endswith("}gridSpan"):
                        raw_span = el.get(f"{w_ns}val")
                        if raw_span and raw_span.isdigit():
                            xml_grid_span = max(1, int(raw_span))

            # Extract cell paragraphs preserving line breaks between paragraphs and <w:sdt> wrappers
            cell_para_texts = _extract_cell_paragraph_texts(cell, doc)
            raw_cell_text = "\n".join(cell_para_texts).strip()

            cell_obj = ExtractedTableCell(
                row_index=r_idx,
                cell_index=effective_col_idx,
                col_span=max(tc_occurrences[tc_id], xml_grid_span),
                raw_text=raw_cell_text,
                is_vertically_merged_continuation=(v_merge == "continue" and not raw_cell_text),
            )
            row_cells.append(cell_obj)

            # Traverse nested tables inside this cell if any exist
            for nested_tbl in cell.tables:
                _extract_table_recursive(
                    tbl=nested_tbl,
                    doc=doc,
                    table_counter=table_counter,
                    all_tables=all_tables,
                    ordered_lines=ordered_lines,
                    is_nested=True,
                    is_textbox=is_textbox,
                    parent_table_index=current_table_index,
                    parent_row_index=r_idx,
                    parent_cell_index=effective_col_idx,
                )

        if any(cell.raw_text for cell in row_cells):
            parsed_rows.append(row_cells)
            flat_row = " | ".join(
                " ".join(cell.raw_text.split()) if cell.raw_text else "-"
                for cell in row_cells
            )
            ordered_lines.append(flat_row)

    table_item = ExtractedTableItem(
        table_index=current_table_index,
        rows=parsed_rows,
        is_nested=is_nested,
        is_textbox=is_textbox,
        parent_table_index=parent_table_index,
        parent_row_index=parent_row_index,
        parent_cell_index=parent_cell_index,
    )
    all_tables.append(table_item)
    return table_item


def _extract_header_footer(
    hf_part,
    kind: str,
    section_index: int,
    variant: str,
    seen_parts: set[int],
) -> ExtractedHeaderFooterItem | None:
    if hf_part is None or hf_part.is_linked_to_previous:
        return None
    part_id = id(hf_part._element)
    if part_id in seen_parts:
        return None
    seen_parts.add(part_id)

    paragraphs = [p.text.strip() for p in hf_part.paragraphs if p.text.strip()]
    tables: list[list[list[str]]] = []
    for tbl in hf_part.tables:
        t_rows: list[list[str]] = []
        for row in tbl.rows:
            seen_tc: set[int] = set()
            cells: list[str] = []
            for cell in row.cells:
                if id(cell._tc) in seen_tc:
                    continue
                seen_tc.add(id(cell._tc))
                cells.append(" ".join(cell.text.split()))
            if any(cells):
                t_rows.append(cells)
        if t_rows:
            tables.append(t_rows)

    if not paragraphs and not tables:
        return None

    return ExtractedHeaderFooterItem(
        kind=kind,
        section_index=section_index,
        variant=variant,
        paragraphs=paragraphs,
        tables=tables,
    )


def _collect_active_txbx_contents(root_elem) -> list:
    """Collect w:txbxContent elements while avoiding mc:AlternateContent Fallback duplicates."""
    results: list = []

    def _walk(node) -> None:
        tag = node.tag
        if tag.endswith("}AlternateContent"):
            has_choice = any(child.tag.endswith("}Choice") for child in node)
            for child in node:
                if has_choice and child.tag.endswith("}Fallback"):
                    continue
                _walk(child)
            return

        if tag.endswith("}txbxContent"):
            results.append(node)
            return

        for child in node:
            _walk(child)

    _walk(root_elem)
    return results


def _extract_direct_paragraph_text(p_elem) -> str:
    """Extract text runs from a paragraph while ignoring nested w:txbxContent and mc:Fallback."""
    chunks: list[str] = []

    def _walk(node) -> None:
        tag = node.tag
        if tag.endswith("}txbxContent") or tag.endswith("}Fallback"):
            return
        if tag.endswith("}t") and node.text:
            chunks.append(node.text)
            return
        if tag.endswith("}tab"):
            chunks.append("\t")
            return
        if tag.endswith("}br") or tag.endswith("}cr"):
            chunks.append("\n")
            return
        for child in node:
            _walk(child)

    _walk(p_elem)
    return "".join(chunks).strip("\r\n")


def _iter_ordered_block_elements(container):
    """Yield <w:p> and <w:tbl> elements in reading order, unwrapping <w:sdt>/<w:sdtContent> controls."""
    for child in container.iterchildren():
        tag = child.tag
        if tag.endswith("}p") or tag.endswith("}tbl"):
            yield child
        elif tag.endswith("}sdt"):
            sdt_content = child.find(
                "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sdtContent"
            )
            if sdt_content is not None:
                yield from _iter_ordered_block_elements(sdt_content)


def _detect_unsupported_xml_elements(
    doc: Document,
    extracted_text_box_count: int = 0,
) -> tuple[bool, bool, bool, list[str]]:
    """Inspect document XML for text boxes, OLE objects, charts, and embedded images."""
    root = doc.element
    has_text_boxes = extracted_text_box_count > 0
    has_embedded_objects = False
    has_images = False
    has_charts = False

    for elem in root.iter():
        tag = elem.tag
        if tag.endswith("}txbxContent"):
            has_text_boxes = True
        elif tag.endswith("}object") or tag.endswith("}OLEObject"):
            has_embedded_objects = True
        elif tag.endswith("}chart") or tag.endswith("}relIds"):
            has_charts = True
        elif tag.endswith("}blip") or tag.endswith("}imagedata") or tag.endswith("}pict"):
            has_images = True

    warnings: list[str] = []
    if has_text_boxes:
        if extracted_text_box_count > 0:
            warnings.append(
                f"The DOCX contains {extracted_text_box_count} floating text box(es) (w:txbxContent); content was extracted via OOXML fallback, though visual layout order may vary."
            )
        else:
            warnings.append(
                "The DOCX contains floating text boxes (w:txbxContent), which python-docx does not extract natively."
            )
    if has_embedded_objects:
        warnings.append(
            "The DOCX contains embedded OLE objects, which cannot be extracted automatically."
        )
    if has_charts:
        warnings.append(
            "The DOCX contains embedded charts or diagrams, which cannot be extracted into laboratory parameters."
        )
    if has_images:
        warnings.append(
            "The DOCX contains embedded images; image/OCR text extraction is not performed."
        )

    return has_text_boxes, has_embedded_objects, has_images, warnings


def extract_docx_content(file_bytes: bytes) -> ExtractedDocxData:
    """Extract ordered paragraphs, tables (including nested), headers/footers, and structure info."""
    validate_docx_bytes(file_bytes)

    try:
        doc = Document(io.BytesIO(file_bytes))
    except (PackageNotFoundError, KeyError, ValueError, zipfile.BadZipFile) as exc:
        raise InvalidDocxError(
            "Could not parse the uploaded DOCX document."
        ) from exc
    except Exception as exc:  # pragma: no cover - defensive guard for malformed XML
        raise InvalidDocxError(
            "The DOCX file appears corrupted or malformed."
        ) from exc

    # 1. Sections, Headers, and Footers
    headers_footers: list[ExtractedHeaderFooterItem] = []
    seen_hf_elements: set[int] = set()
    section_count = len(doc.sections)

    for s_idx, section in enumerate(doc.sections):
        for variant_name, attr in (
            ("primary", section.header),
            ("first_page", section.first_page_header),
            ("even_page", section.even_page_header),
        ):
            item = _extract_header_footer(
                attr, "header", s_idx, variant_name, seen_hf_elements
            )
            if item:
                headers_footers.append(item)
        for variant_name, attr in (
            ("primary", section.footer),
            ("first_page", section.first_page_footer),
            ("even_page", section.even_page_footer),
        ):
            item = _extract_header_footer(
                attr, "footer", s_idx, variant_name, seen_hf_elements
            )
            if item:
                headers_footers.append(item)

    # 2. Body traversal in document order (paragraphs, tables, nested tables, section breaks)
    ordered_blocks: list[ExtractedParagraphItem | ExtractedTableItem] = []
    paragraphs: list[ExtractedParagraphItem] = []
    tables: list[ExtractedTableItem] = []
    ordered_lines: list[str] = []

    para_idx = 0
    table_counter = [0]
    current_section_idx = 0
    text_box_count = 0
    seen_txbx_elems: set = set()
    seen_para_elems: set = set()

    def _extract_txbx_blocks_from(element, section_idx: int) -> None:
        nonlocal para_idx, text_box_count
        for txbx in _collect_active_txbx_contents(element):
            if txbx in seen_txbx_elems:
                continue
            seen_txbx_elems.add(txbx)
            text_box_count += 1
            for tb_child in txbx.iterchildren():
                tb_tag = tb_child.tag
                if tb_tag.endswith("}p"):
                    if tb_child in seen_para_elems:
                        continue
                    seen_para_elems.add(tb_child)
                    tb_para = Paragraph(tb_child, doc)
                    tb_raw = tb_para.text.strip("\r\n")
                    if tb_raw.strip():
                        tb_style = tb_para.style.name if tb_para.style else None
                        tb_item = ExtractedParagraphItem(
                            paragraph_index=para_idx,
                            raw_text=tb_raw,
                            style_name=tb_style,
                            section_index=section_idx,
                            is_textbox=True,
                        )
                        paragraphs.append(tb_item)
                        ordered_blocks.append(tb_item)
                        ordered_lines.append(tb_raw)
                        para_idx += 1
                elif tb_tag.endswith("}tbl"):
                    tb_tbl = Table(tb_child, doc)
                    collected_tb_tables: list[ExtractedTableItem] = []
                    top_tb_table = _extract_table_recursive(
                        tbl=tb_tbl,
                        doc=doc,
                        table_counter=table_counter,
                        all_tables=collected_tb_tables,
                        ordered_lines=ordered_lines,
                        is_nested=False,
                        is_textbox=True,
                    )
                    if top_tb_table.rows or len(collected_tb_tables) > 1:
                        ordered_blocks.append(top_tb_table)
                        tables.extend(collected_tb_tables)

    for child in _iter_ordered_block_elements(doc.element.body):
        tag = child.tag
        if tag.endswith("}p"):
            if child not in seen_para_elems:
                seen_para_elems.add(child)
                para = Paragraph(child, doc)
                # Direct paragraph text (python-docx para.text also concatenates nested textbox w:t;
                # extract only direct run text outside w:txbxContent when text boxes are present)
                if _collect_active_txbx_contents(child):
                    raw_text = _extract_direct_paragraph_text(child)
                else:
                    raw_text = para.text.strip("\r\n")

                if raw_text.strip():
                    style_name = para.style.name if para.style else None
                    item = ExtractedParagraphItem(
                        paragraph_index=para_idx,
                        raw_text=raw_text,
                        style_name=style_name,
                        section_index=current_section_idx,
                    )
                    paragraphs.append(item)
                    ordered_blocks.append(item)
                    ordered_lines.append(raw_text)
                    para_idx += 1

            _extract_txbx_blocks_from(child, current_section_idx)

            # Track inline section break inside paragraph properties (<w:pPr><w:sectPr>)
            p_pr = child.find(
                "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pPr"
            )
            if p_pr is not None:
                if (
                    p_pr.find(
                        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sectPr"
                    )
                    is not None
                ):
                    current_section_idx += 1

        elif tag.endswith("}tbl"):
            tbl = Table(child, doc)
            collected_tables: list[ExtractedTableItem] = []
            top_item = _extract_table_recursive(
                tbl=tbl,
                doc=doc,
                table_counter=table_counter,
                all_tables=collected_tables,
                ordered_lines=ordered_lines,
                is_nested=False,
            )
            if top_item.rows or len(collected_tables) > 1:
                ordered_blocks.append(top_item)
                tables.extend(collected_tables)
            _extract_txbx_blocks_from(child, current_section_idx)

    # Include unique header/footer text blocks in preserved text if present
    hf_lines: list[str] = []
    for hf in headers_footers:
        hf_lines.extend(hf.paragraphs)
        for row_group in hf.tables:
            for row in row_group:
                hf_lines.append(" | ".join(c or "-" for c in row))

    combined_lines = []
    if hf_lines:
        combined_lines.append("[Document Headers/Footers]")
        combined_lines.extend(hf_lines)
        combined_lines.append("[Document Body]")
    combined_lines.extend(ordered_lines)

    extracted_text = "\n".join(combined_lines)
    nested_table_count = sum(1 for t in tables if t.is_nested)

    (
        has_text_boxes,
        has_embedded_objects,
        has_images,
        unsupported_warnings,
    ) = _detect_unsupported_xml_elements(doc, extracted_text_box_count=text_box_count)

    logger.debug(
        "Extracted DOCX structure: sections=%d paragraphs=%d tables=%d nested=%d text_boxes=%d",
        max(section_count, current_section_idx + 1),
        len(paragraphs),
        len(tables),
        nested_table_count,
        text_box_count,
    )

    return ExtractedDocxData(
        ordered_blocks=ordered_blocks,
        paragraphs=paragraphs,
        tables=tables,
        headers_footers=headers_footers,
        extracted_text=extracted_text,
        section_count=max(section_count, current_section_idx + 1),
        nested_table_count=nested_table_count,
        has_text_boxes=has_text_boxes,
        text_box_count=text_box_count,
        has_embedded_objects=has_embedded_objects,
        has_images=has_images,
        unsupported_content_warnings=unsupported_warnings,
    )
