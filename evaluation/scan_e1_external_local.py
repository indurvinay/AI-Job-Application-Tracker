"""
Local-only, zero-Gemini, zero-PII ATS scan of PDFs inside paper_evidence/all resumes/.
- Assigns anonymized IDs H01..Hnn (NO filenames, NO names, NO emails, NO phone numbers saved).
- Does NOT invent ground-truth labels (precision/recall/F1 stay NOT MEASURED until
  e1_label_check.csv is filled by author with creator + verified labels).
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ai-service"))

from scoring import evaluate_ats_resume, inspect_pdf_and_extract  # noqa: E402

RESUMES_DIR = ROOT / "paper_evidence" / "all resumes"
RAW_DIR = ROOT / "paper_evidence" / "raw"


def main():
    all_files = sorted(p for p in RESUMES_DIR.iterdir() if p.is_file())
    ext_counts = dict(sorted(Counter(p.suffix.lower() for p in all_files).items()))
    pdfs = [p for p in all_files if p.suffix.lower() == ".pdf"]

    rows = []
    warning_counts: Counter = Counter()
    for idx, pdf_path in enumerate(pdfs, start=1):
        anon_id = f"H{idx:02d}"
        data = pdf_path.read_bytes()
        info = inspect_pdf_and_extract(data)
        res = evaluate_ats_resume(
            info["text"],
            page_count=info["page_count"],
            table_count=info["table_count"],
            image_count=info["image_count"],
            multi_column_pages=info["multi_column_pages"],
            parse_error=info["parse_error"],
        )
        codes = sorted(w["code"] for w in res["warnings"])
        for c in codes:
            warning_counts[c] += 1
        rows.append({
            "anon_id": anon_id,
            "file_size_bytes": len(data),
            "parseability_score": res["parseability_score"],
            "word_count": res["word_count"],
            "page_count": res["page_count"],
            "table_count": res["table_count"],
            "image_count": res["image_count"],
            "multi_column_pages": ";".join(map(str, res["multi_column_pages"])),
            "has_email": bool(res["contact_info"]["email"]),
            "has_phone": bool(res["contact_info"]["phone"]),
            "has_linkedin": bool(res["contact_info"]["linkedin"]),
            "has_github": bool(res["contact_info"]["github"]),
            "predicted_warnings": ";".join(codes),
            "parse_error": bool(info["parse_error"]),
        })

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if rows:
        with (RAW_DIR / "e1_external_unlabelled_scan.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    summary = {
        "experiment": "E1_author_or_friend_made_unlabelled_scan",
        "gemini_calls_made": 0,
        "pii_saved": False,
        "files_by_extension": ext_counts,
        "pdfs_scanned": len(pdfs),
        "meets_20_pdf_requirement": len(pdfs) >= 20,
        "non_pdf_files_skipped": len(all_files) - len(pdfs),
        "scores_min_median_max": (
            [
                min(r["parseability_score"] for r in rows),
                sorted(r["parseability_score"] for r in rows)[len(rows) // 2],
                max(r["parseability_score"] for r in rows),
            ]
            if rows
            else []
        ),
        "warning_flag_counts": dict(sorted(warning_counts.items())),
        "precision_recall_f1": "NOT MEASURED — e1_label_check.csv is header-only (needs creator + verified ground-truth labels).",
    }
    (RAW_DIR / "e1_external_unlabelled_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
