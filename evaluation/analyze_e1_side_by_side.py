"""
Compare ORIGINAL vs CORRECTED E1 metrics side by side.
Rule: ONLY fix LOW_WORD_COUNT ground-truth label where extracted word_count < 200.
Do NOT alter detector code, e1_synthetic_cases.csv, or heading defect labels.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "paper_evidence" / "raw"

ALL_DEFECT_CODES = [
    "MISSING_EMAIL",
    "MISSING_PHONE",
    "MISSING_LINKEDIN",
    "MISSING_GITHUB",
    "MISSING_EXPERIENCE",
    "MISSING_EDUCATION",
    "MISSING_SKILLS",
    "LOW_WORD_COUNT",
    "HIGH_WORD_COUNT",
    "TOO_LONG",
    "TABLE_DETECTED",
    "IMAGE_DETECTED",
    "MULTI_COLUMN_DETECTED",
    "SCANNED_OR_UNREADABLE",
]


def score_rows(rows, use_corrected: bool):
    counts = {d: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for d in ALL_DEFECT_CODES}
    exact = 0
    for r in rows:
        exp = set(x for x in r["expected"].split(";") if x)
        if use_corrected and "MULTI_COLUMN" in r["case_id"] and int(r["word_count"]) < 200:
            exp.add("LOW_WORD_COUNT")
        pred = set(x for x in r["predicted"].split(";") if x)
        if exp == pred:
            exact += 1
        for d in ALL_DEFECT_CODES:
            ie, ip = d in exp, d in pred
            if ie and ip:
                counts[d]["tp"] += 1
            elif (not ie) and ip:
                counts[d]["fp"] += 1
            elif ie and (not ip):
                counts[d]["fn"] += 1
            else:
                counts[d]["tn"] += 1

    metrics = {}
    tot_tp = tot_fp = tot_fn = tot_tn = 0
    f1s = []
    for d in ALL_DEFECT_CODES:
        c = counts[d]
        tp, fp, fn, tn = c["tp"], c["fp"], c["fn"], c["tn"]
        tot_tp += tp; tot_fp += fp; tot_fn += fn; tot_tn += tn
        p = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * p * rec / (p + rec)) if (p + rec) else 0.0
        f1s.append(f1)
        metrics[d] = {**c, "precision": round(p, 4), "recall": round(rec, 4), "f1": round(f1, 4)}

    mp = tot_tp / (tot_tp + tot_fp) if (tot_tp + tot_fp) else 0.0
    mr = tot_tp / (tot_tp + tot_fn) if (tot_tp + tot_fn) else 0.0
    mf1 = (2 * mp * mr / (mp + mr)) if (mp + mr) else 0.0
    return {
        "exact_match_cases": exact,
        "metrics_by_defect": metrics,
        "micro": {"tp": tot_tp, "fp": tot_fp, "fn": tot_fn, "tn": tot_tn, "precision": round(mp, 4), "recall": round(mr, 4), "f1": round(mf1, 4)},
        "macro_f1": round(sum(f1s) / len(f1s), 4),
    }


def main():
    rows = list(csv.DictReader((RAW_DIR / "e1_synthetic_cases.csv").open(encoding="utf-8")))
    mc_audit = [
        {
            "case_id": r["case_id"],
            "word_count": int(r["word_count"]),
            "under_200_words": int(r["word_count"]) < 200,
            "original_expected": r["expected"],
            "predicted": r["predicted"],
        }
        for r in rows
        if "MULTI_COLUMN" in r["case_id"]
    ]
    mc_audit.sort(key=lambda x: x["case_id"])

    out = {
        "total_pdfs": len(rows),
        "multi_column_word_count_audit": mc_audit,
        "labelling_errors_found": sum(1 for x in mc_audit if x["under_200_words"]),
        "original": score_rows(rows, use_corrected=False),
        "corrected_low_word_count_gt_only": score_rows(rows, use_corrected=True),
        "note": (
            "Only LOW_WORD_COUNT ground-truth was corrected on the 6 multi-column PDFs whose "
            "actual word counts are <200. MISSING_EXPERIENCE, MISSING_EDUCATION, and MISSING_SKILLS "
            "remain counted as false positives (real parser/heading-merging limitation)."
        ),
    }
    (RAW_DIR / "e1_synthetic_side_by_side.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
