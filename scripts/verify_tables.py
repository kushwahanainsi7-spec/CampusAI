"""Spot-check extracted curriculum tables against raw PDF pages."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from src.pdf_loader import extract_pdf


SAMPLE_PAGES = [15, 17, 23, 24, 25]


def main() -> None:
    pages = extract_pdf(config.PDF_PATH, cache_path=config.EXTRACTED_PAGES_PATH, force=True)
    total_tables = sum(p["table_count"] for p in pages)
    pages_with_tables = sum(1 for p in pages if p["table_count"] > 0)
    print(f"Extracted {len(pages)} PDF pages.")
    print(f"Pages containing detected tables: {pages_with_tables} (total tables: {total_tables})")

    report_lines = [
        "# Table Extraction Verification Report",
        "",
        f"- **PDF:** `{config.PDF_PATH.name}`",
        f"- **Total PDF Pages:** {len(pages)}",
        f"- **Pages with Tables:** {pages_with_tables}",
        f"- **Total Tables Detected:** {total_tables}",
        "",
    ]

    by_page = {p["pdf_page"]: p for p in pages}
    for pnum in SAMPLE_PAGES:
        p = by_page.get(pnum)
        if not p:
            continue
        print(f"\n=== PDF PAGE {pnum} | Printed Page {p['printed_page']} | Tables: {p['table_count']} ===")
        print(p["text"][:1600])
        report_lines.extend([
            f"## PDF Page {pnum} (Printed Page {p['printed_page']}) — {p['table_count']} table(s)",
            "",
            "```markdown",
            p["text"][:3000],
            "```",
            "",
        ])

    out_path = config.RESULTS_DIR / "table_extraction_check.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"\nSaved verification report to {out_path}")


if __name__ == "__main__":
    main()
