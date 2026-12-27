"""PDF extraction with PyMuPDF, printed page detection, and table formatting."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Optional

import pymupdf


HEADER_PATTERNS = [
    re.compile(
        r"^AICTE Model Curriculum for UG Degree Course in Computer Science and "
        r"Engineering\s*\(Artificial Intelligence and Data Science\s*\(AI&DS\)\)\s*$",
        re.IGNORECASE,
    ),
]


def _clean_cell(value: Optional[str]) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def _table_to_markdown(rows: List[List[Optional[str]]]) -> str:
    cleaned_rows = [[_clean_cell(c) for c in row] for row in rows]
    cleaned_rows = [r for r in cleaned_rows if any(cell for cell in r)]
    if not cleaned_rows:
        return ""
    num_cols = max(len(r) for r in cleaned_rows)
    padded = [r + [""] * (num_cols - len(r)) for r in cleaned_rows]
    header = padded[0]
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(["---"] * num_cols) + " |",
    ]
    for row in padded[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def _detect_printed_page_and_strip_header(raw_text: str, pdf_page: int) -> tuple[Optional[int], str]:
    """Strip the repeating AICTE header and extract the printed page number."""
    lines = raw_text.splitlines()
    cleaned_lines: List[str] = []
    printed_page: Optional[int] = None
    header_checked = False

    for line in lines:
        stripped = line.strip()
        if not header_checked:
            if not stripped:
                continue
            if any(p.match(stripped) for p in HEADER_PATTERNS):
                continue
            if printed_page is None and re.fullmatch(r"\d{1,3}", stripped):
                candidate = int(stripped)
                # AICTE PDF has printed page = pdf_page - 1 (or within +/-5)
                if abs(candidate - (pdf_page - 1)) <= 5:
                    printed_page = candidate
                    header_checked = True
                    continue
            header_checked = True
        cleaned_lines.append(line.rstrip())

    body = "\n".join(cleaned_lines)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return printed_page, body


def _rect_intersects_any(rect: pymupdf.Rect, bboxes: List[pymupdf.Rect]) -> bool:
    for bb in bboxes:
        if rect.intersects(bb):
            # Ignore tiny border grazes; check meaningful overlap
            inter = rect & bb
            if inter.get_area() > 0.35 * max(rect.get_area(), 1.0):
                return True
    return False


def extract_page_with_tables(page: pymupdf.Page, pdf_page_num: int) -> Dict:
    """Extract a single page combining non-table text blocks and Markdown tables
    in top-to-bottom reading order so curriculum tables are not garbled or duplicated.
    """
    raw_text = page.get_text("text") or ""
    printed_page, _ = _detect_printed_page_and_strip_header(raw_text, pdf_page_num)

    elements: List[tuple[float, str, str]] = []  # (y0, kind, content)
    table_bboxes: List[pymupdf.Rect] = []
    table_count = 0

    try:
        found = page.find_tables()
        tables = found.tables if found and found.tables else []
    except Exception:
        tables = []

    for tbl in tables:
        try:
            rows = tbl.extract()
        except Exception:
            continue
        md = _table_to_markdown(rows)
        if not md:
            continue
        bb = pymupdf.Rect(tbl.bbox)
        table_bboxes.append(bb)
        elements.append((bb.y0, "table", md))
        table_count += 1

    # Add non-table text blocks in reading order
    blocks = page.get_text("blocks") or []
    for blk in blocks:
        if len(blk) < 7 or blk[6] != 0:  # text block only
            continue
        rect = pymupdf.Rect(blk[:4])
        if _rect_intersects_any(rect, table_bboxes):
            continue
        text = blk[4].strip()
        if not text:
            continue
        # Filter repeating header lines and standalone printed page number at top
        if any(p.match(text.replace("\n", " ").strip()) for p in HEADER_PATTERNS):
            continue
        if printed_page is not None and rect.y0 < 95 and text.strip() == str(printed_page):
            continue
        elements.append((rect.y0, "text", text))

    elements.sort(key=lambda item: item[0])
    combined_parts: List[str] = []
    for _, kind, content in elements:
        if kind == "table":
            combined_parts.append(f"[TABLE]\n{content}\n[/TABLE]")
        else:
            combined_parts.append(content)

    full_text = "\n\n".join(combined_parts).strip()
    full_text = re.sub(r"\n{3,}", "\n\n", full_text)

    # Also keep raw text fallback if structured extraction returned empty
    if not full_text:
        _, full_text = _detect_printed_page_and_strip_header(raw_text, pdf_page_num)

    return {
        "pdf_page": pdf_page_num,
        "printed_page": printed_page,
        "table_count": table_count,
        "char_count": len(full_text),
        "text": full_text,
    }


def extract_pdf(pdf_path: Path, cache_path: Optional[Path] = None, force: bool = False) -> List[Dict]:
    """Extract all pages from the PDF with PyMuPDF and cache to JSONL."""
    if cache_path and cache_path.exists() and not force:
        pages: List[Dict] = []
        with cache_path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    pages.append(json.loads(line))
        if pages:
            return pages

    doc = pymupdf.open(str(pdf_path))
    pages = []
    for idx in range(len(doc)):
        pages.append(extract_page_with_tables(doc[idx], idx + 1))
    doc.close()

    if cache_path:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with cache_path.open("w", encoding="utf-8") as f:
            for p in pages:
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

    return pages


def get_pdf_info(pdf_path: Path) -> Dict:
    """Read basic verified PDF metadata."""
    if not pdf_path.exists():
        return {"exists": False, "page_count": 0, "title": "", "size_mb": 0.0}
    doc = pymupdf.open(str(pdf_path))
    info = {
        "exists": True,
        "page_count": len(doc),
        "title": doc.metadata.get("title", "") or pdf_path.name,
        "size_mb": round(pdf_path.stat().st_size / (1024 * 1024), 2),
    }
    doc.close()
    return info
