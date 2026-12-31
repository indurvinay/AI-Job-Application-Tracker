"""
E1 (RQ1) — Deterministic ATS Defect Detection on 100 FRESH synthetic PDFs.
Zero overlap with benchmark/benchmark_v2.py. No code, prompt, or weight edits.
Fixed seed: 20261230.

Composition (exact total N = 100 across 4 independent layout styles):
  - 16 clean single-column controls (including right-aligned dates, Indian/US/UK phones,
       node.js / go / c++ / c# / R)
  -  6 MISSING_EMAIL
  -  6 MISSING_PHONE (with non-phone numbers like 2020-2024 and ZIP codes)
  -  6 MISSING_LINKEDIN
  -  6 MISSING_GITHUB
  -  6 MISSING_EXPERIENCE (with decoy word 'EXPERIENCED' in body prose)
  -  6 MISSING_EDUCATION
  -  6 MISSING_SKILLS (with decoy word 'NOSKILLS' in name/body)
  -  6 LOW_WORD_COUNT (< 200 words)
  -  6 HIGH_WORD_COUNT (> 1200 words)
  -  6 TOO_LONG (3 pages)
  -  6 TABLE_DETECTED (bordered grids and horizontal-rule tables)
  -  6 IMAGE_DETECTED (embedded raster XObject)
  -  6 MULTI_COLUMN_DETECTED (true 2-column sidebar & 50/50 split)
  -  6 SCANNED_OR_UNREADABLE (empty page, image-only page, corrupted bytes)
Total = 16 + 14 * 6 = 100 PDFs.

Outputs:
  paper_evidence/raw/e1_synthetic_cases.csv
  paper_evidence/raw/e1_synthetic_metrics.json
"""

from __future__ import annotations

import csv
import io
import json
import random
import sys
from pathlib import Path
from typing import List, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ai-service"))

from scoring import evaluate_ats_resume, inspect_pdf_and_extract  # noqa: E402

RAW_DIR = ROOT / "paper_evidence" / "raw"
SEED = 20261230

PHONES = [
    "+91 98765 43210",
    "+91-9123456789",
    "+1-415-555-0194",
    "(617) 555-0132",
    "+44 20 7946 0958",
    "98200 11223",
]

BASE_EXPERIENCE_LINES = [
    "Engineered RESTful API endpoints with FastAPI, Pydantic, and PostgreSQL indexes.",
    "Delivered responsive React and TypeScript interfaces for workflow monitoring dashboards.",
    "Improved batch report generation pipelines cutting median response latency significantly.",
    "Authored automated unit and integration tests using pytest and Node built-in test runner.",
    "Maintained containerized Docker builds and GitHub Actions continuous integration workflows.",
    "Documented API contracts, deployment runbooks, and environment configuration templates.",
    "Collaborated with product designers to simplify onboarding forms and accessibility labels.",
    "Performed code reviews focused on security, input validation, and database query plans.",
]

BASE_SKILLS_LINE = "Python, FastAPI, node.js., go., c++,, c#., R, PostgreSQL, React, TypeScript, Docker, Git, SQL"
BASE_EDU_LINE = "B.Tech in Computer Science, Coastal Institute of Technology (2018 - 2022)"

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


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_pdf(
    pages_items: List[List[Tuple[float, float, str]]],
    *,
    font_name: str = "/Helvetica",
    font_size: float = 9.0,
    draw_table_grid: bool = False,
    horizontal_rules_table: bool = False,
    include_image: bool = False,
) -> bytes:
    objs: List[bytes] = []

    def add(data: bytes) -> int:
        objs.append(data)
        return len(objs)

    f_id = add(f"<< /Type /Font /Subtype /Type1 /BaseFont {font_name} >>".encode("ascii"))
    im_id = None
    if include_image:
        rgb = b"\x33\x66\xcc" * 4
        im_id = add(
            f"<< /Type /XObject /Subtype /Image /Width 2 /Height 2 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Length {len(rgb)} >>\nstream\n".encode("ascii")
            + rgb
            + b"\nendstream"
        )
    pages_id = add(b"")
    page_ids: List[int] = []

    for p_idx, items in enumerate(pages_items):
        parts = ["BT", f"/F1 {font_size:.1f} Tf"]
        for x, y, txt in items:
            parts.append(f"1 0 0 1 {x:.1f} {y:.1f} Tm ({_esc(txt)}) Tj")
        parts.append("ET")

        if p_idx == 0 and draw_table_grid:
            x0, x1, x2 = 48, 220, 480
            ys = [150, 130, 110, 90]
            parts.append("0.8 w")
            for yy in ys:
                parts.append(f"{x0} {yy} m {x2} {yy} l S")
            for xx in (x0, x1, x2):
                parts.append(f"{xx} {ys[0]} m {xx} {ys[-1]} l S")
            for (c1, c2), ry in zip([("Area", "Tools"), ("Web", "React"), ("API", "FastAPI")], [136, 116, 96]):
                parts.append(f"BT /F1 8 Tf 1 0 0 1 {x0 + 5} {ry} Tm ({c1}) Tj ET")
                parts.append(f"BT /F1 8 Tf 1 0 0 1 {x1 + 5} {ry} Tm ({c2}) Tj ET")

        if p_idx == 0 and horizontal_rules_table:
            x0, x1, x2 = 48, 230, 490
            ys = [155, 135, 115, 95]
            parts.append("0.8 w")
            for yy in ys:
                parts.append(f"{x0} {yy} m {x2} {yy} l S")
            for (c1, c2), ry in zip([("Skill", "Level"), ("Python", "Advanced"), ("SQL", "Advanced")], [141, 121, 101]):
                parts.append(f"BT /F1 8 Tf 1 0 0 1 {x0 + 4} {ry} Tm ({c1}) Tj ET")
                parts.append(f"BT /F1 8 Tf 1 0 0 1 {x1 + 4} {ry} Tm ({c2}) Tj ET")

        if p_idx == 0 and include_image and im_id is not None:
            parts.append("q 36 0 0 36 510 725 cm /Im1 Do Q")

        stream = "\n".join(parts).encode("latin-1", errors="replace")
        c_id = add(
            f"<< /Length {len(stream)} >>\nstream\n".encode("ascii")
            + stream
            + b"\nendstream"
        )
        res = f"<< /Font << /F1 {f_id} 0 R >>"
        if p_idx == 0 and include_image and im_id is not None:
            res += f" /XObject << /Im1 {im_id} 0 R >>"
        res += " >>"
        pid = add(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] /Resources {res} /Contents {c_id} 0 R >>".encode("ascii")
        )
        page_ids.append(pid)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objs[pages_id - 1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")
    cat_id = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii"))

    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offs = [0]
    for i, obj in enumerate(objs, 1):
        offs.append(buf.tell())
        buf.write(f"{i} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    xref = buf.tell()
    buf.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for o in offs[1:]:
        buf.write(f"{o:010d} 00000 n \n".encode("ascii"))
    buf.write(f"trailer\n<< /Size {len(objs) + 1} /Root {cat_id} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
    return buf.getvalue()


def make_single_col_items(
    idx: int,
    *,
    template: str,
    omit: Optional[str] = None,
    right_dates: bool = False,
) -> List[List[Tuple[float, float, str]]]:
    left_x = 46 if template in ("A", "C") else 52
    y = 752
    items: List[Tuple[float, float, str]] = []
    step = 13.5 if template == "C" else 14.5

    name = f"SYNTHETIC CANDIDATE {idx:03d}" + (" NOSKILLS" if omit == "MISSING_SKILLS" else "")
    items.append((left_x, y, name))
    y -= step

    contact_parts = []
    if omit != "MISSING_EMAIL":
        contact_parts.append(f"cand{idx:03d}@example.org")
    if omit != "MISSING_PHONE":
        contact_parts.append(PHONES[idx % len(PHONES)])
    else:
        contact_parts.append("Batch 2020-2024 ZIP 500001")  # negative control
    if omit != "MISSING_LINKEDIN":
        contact_parts.append(f"linkedin.com/in/cand-{idx:03d}")
    if omit != "MISSING_GITHUB":
        contact_parts.append(f"github.com/cand{idx:03d}")
    items.append((left_x, y, " | ".join(contact_parts) if contact_parts else "Hyderabad, India"))
    y -= step * 1.4

    if omit == "LOW_WORD_COUNT":
        items.append((left_x, y, "EXPERIENCE"))
        y -= step
        items.append((left_x, y, "Short developer profile building small APIs and web pages."))
        y -= step
        items.append((left_x, y, "EDUCATION"))
        y -= step
        items.append((left_x, y, "B.Sc. Computer Science"))
        y -= step
        items.append((left_x, y, "SKILLS"))
        y -= step
        items.append((left_x, y, "Python, React, SQL, Docker"))
        return [items]

    # EXPERIENCE
    if omit != "MISSING_EXPERIENCE":
        items.append((left_x, y, "EXPERIENCE"))
        y -= step
    else:
        items.append((left_x, y, "CAREER RECORD"))
        y -= step
        items.append((left_x, y, "Experienced software builder delivering customer web tools."))
        y -= step

    for r in range(3):
        role_title = f"Software Engineer {r + 1} - Synthetic Corp {r + 1}"
        if right_dates:
            items.append((left_x, y, role_title))
            items.append((468, y, f"Jan 202{r} - Dec 202{r + 1}"))
        else:
            items.append((left_x, y, f"{role_title} (Jan 202{r} - Dec 202{r + 1})"))
        y -= step
        for line in BASE_EXPERIENCE_LINES[:5]:
            items.append((left_x, y, f"- {line}"))
            y -= step
        y -= 4

    # EDUCATION
    items.append((left_x, y, "EDUCATION" if omit != "MISSING_EDUCATION" else "ACADEMIC CREDENTIALS LISTING"))
    y -= step
    items.append((left_x, y, BASE_EDU_LINE))
    y -= step * 1.2

    # SKILLS
    items.append((left_x, y, "SKILLS" if omit != "MISSING_SKILLS" else "DAILY TOOLKIT"))
    y -= step
    items.append((left_x, y, BASE_SKILLS_LINE))
    y -= step * 1.2

    # Padding prose to guarantee >= 230 words cleanly
    items.append((left_x, y, "PROJECTS"))
    y -= step
    for k in range(3):
        items.append((left_x, y, f"- Project {k + 1}: Built tracking pipelines with authentication, analytics charts, and clean test coverage."))
        y -= step

    if omit == "HIGH_WORD_COUNT":
        # Two dense pages > 1250 words total (so TOO_LONG does not fire, only HIGH_WORD_COUNT)
        p2: List[Tuple[float, float, str]] = []
        y2 = 750
        filler = (
            "Designed reliable distributed microservice pipelines handling asynchronous validation, structured logging, "
            "observability metrics, schema migrations, automated regression testing, and reproducible container builds."
        )
        for _ in range(28):
            items_target = items if y > 80 else p2
            if items_target is items:
                items.append((left_x, y, filler))
                y -= 13
            else:
                p2.append((left_x, y2, filler))
                y2 -= 13
        # Keep filling page 2 to comfortably exceed 1200 words
        while len(p2) < 42:
            p2.append((left_x, y2, filler))
            y2 -= 13
        return [items, p2]

    if omit == "TOO_LONG":
        p2 = [(left_x, 750 - i * 16, f"- Additional experience line {i + 1}: maintained backend services and automated checks.") for i in range(6)]
        p3 = [(left_x, 750 - i * 16, f"- Additional project note {i + 1}: documented REST API schemas and monitoring alerts.") for i in range(6)]
        return [items, p2, p3]

    return [items]


def make_two_column_pdf(idx: int, split: str) -> bytes:
    left_x = 46
    right_x = 240 if split == "sidebar" else 310
    items: List[Tuple[float, float, str]] = [
        (left_x, 752, f"TWO COL CANDIDATE {idx:03d}"),
        (left_x, 736, f"tc{idx:03d}@example.org | {PHONES[idx % len(PHONES)]} | linkedin.com/in/tc-{idx:03d} | github.com/tc{idx:03d}"),
    ]
    left_col = [
        "SKILLS",
        "Python FastAPI SQL",
        "React TypeScript Vite",
        "Docker Linux Git",
        "PostgreSQL Prisma",
        "EDUCATION",
        "B.Tech Computer Sci",
        "Harbor Tech College",
        "2018 to 2022",
        "LANGUAGES",
        "English Hindi Telugu",
        "CERTIFICATIONS",
        "Cloud Basics Badge",
    ]
    right_col = [
        "EXPERIENCE",
        "Built REST API services for workflow tracking apps",
        "Designed Postgres tables and query tuning plans",
        "Implemented JWT authentication and rate limiting",
        "Shipped React Kanban board and analytics charts",
        "Added unit tests for backend auth and cron logic",
        "Maintained Docker containers and CI test checks",
        "Reviewed pull requests across engineering squads",
        "Documented API endpoints and deployment guides",
        "Collaborated on sprint planning and bug triage",
        "Monitored p95 latency and service uptime logs",
        "Supported accessibility and mobile UI cleanup",
        "Delivered reproducible synthetic test harnesses",
    ]
    y = 708
    for ll, rl in zip(left_col, right_col):
        items.append((left_x, y, ll))
        items.append((right_x, y, rl))
        y -= 18
    return build_pdf([items], font_name="/Helvetica" if split == "sidebar" else "/Times-Roman")


def main():
    rng = random.Random(SEED)
    cases = []
    cid = 1
    fonts = {"A": "/Times-Roman", "B": "/Helvetica", "C": "/Courier", "D": "/Helvetica"}

    # 16 clean controls across templates A-D (including right-aligned dates on B & D)
    for k in range(16):
        tmpl = ["A", "B", "C", "D"][k % 4]
        rd = tmpl in ("B", "D")
        pages = make_single_col_items(cid, template=tmpl, right_dates=rd)
        pdf_bytes = build_pdf(pages, font_name=fonts[tmpl], font_size=8.5 if tmpl == "C" else 9.0)
        cases.append((f"E1_{cid:03d}_clean_{tmpl}", tmpl, set(), pdf_bytes))
        cid += 1

    # 11 content/length/page defects x 6 = 66
    simple_defects = [
        "MISSING_EMAIL", "MISSING_PHONE", "MISSING_LINKEDIN", "MISSING_GITHUB",
        "MISSING_EXPERIENCE", "MISSING_EDUCATION", "MISSING_SKILLS",
        "LOW_WORD_COUNT", "HIGH_WORD_COUNT", "TOO_LONG",
    ]
    for defect in simple_defects:
        for k in range(6):
            tmpl = ["A", "B", "C", "D"][(cid + k) % 4]
            pages = make_single_col_items(cid, template=tmpl, omit=defect, right_dates=(tmpl == "B"))
            pdf_bytes = build_pdf(pages, font_name=fonts[tmpl], font_size=8.5 if tmpl == "C" else 9.0)
            cases.append((f"E1_{cid:03d}_{defect}", tmpl, {defect}, pdf_bytes))
            cid += 1

    # 6 TABLE_DETECTED (3 bordered grid, 3 horizontal-rule table)
    for k in range(6):
        tmpl = ["A", "B", "C"][k % 3]
        pages = make_single_col_items(cid, template=tmpl)
        pdf_bytes = build_pdf(
            pages,
            font_name=fonts[tmpl],
            draw_table_grid=(k < 3),
            horizontal_rules_table=(k >= 3),
        )
        cases.append((f"E1_{cid:03d}_TABLE_DETECTED", tmpl, {"TABLE_DETECTED"}, pdf_bytes))
        cid += 1

    # 6 IMAGE_DETECTED
    for k in range(6):
        tmpl = ["A", "B", "D"][k % 3]
        pages = make_single_col_items(cid, template=tmpl)
        pdf_bytes = build_pdf(pages, font_name=fonts[tmpl], include_image=True)
        cases.append((f"E1_{cid:03d}_IMAGE_DETECTED", tmpl, {"IMAGE_DETECTED"}, pdf_bytes))
        cid += 1

    # 6 MULTI_COLUMN_DETECTED (3 sidebar, 3 equal 50/50 split)
    for k in range(6):
        split = "sidebar" if k < 3 else "equal"
        pdf_bytes = make_two_column_pdf(cid, split=split)
        cases.append((f"E1_{cid:03d}_MULTI_COLUMN_{split}", "D", {"MULTI_COLUMN_DETECTED"}, pdf_bytes))
        cid += 1

    # 6 SCANNED_OR_UNREADABLE (2 empty page, 2 image-only page, 2 corrupt bytes)
    for k in range(6):
        if k < 2:
            pdf_bytes = build_pdf([[]])
        elif k < 4:
            pdf_bytes = build_pdf([[]], include_image=True)
        else:
            pdf_bytes = b"%PDF-1.4\nCORRUPTED_BINARY_DATA_NOT_A_VALID_PDF"
        cases.append((f"E1_{cid:03d}_SCANNED_OR_UNREADABLE", "D", {"SCANNED_OR_UNREADABLE"}, pdf_bytes))
        cid += 1

    assert len(cases) == 100, f"Expected 100 cases, got {len(cases)}"
    rng.shuffle(cases)

    counts = {d: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for d in ALL_DEFECT_CODES}
    rows = []
    for name, tmpl, expected, pdf_bytes in cases:
        info = inspect_pdf_and_extract(pdf_bytes)
        res = evaluate_ats_resume(
            info["text"],
            page_count=info["page_count"],
            table_count=info["table_count"],
            image_count=info["image_count"],
            multi_column_pages=info["multi_column_pages"],
            parse_error=info["parse_error"],
        )
        predicted = {w["code"] for w in res["warnings"]}
        rows.append({
            "case_id": name,
            "template": tmpl,
            "parseability_score": res["parseability_score"],
            "word_count": res["word_count"],
            "page_count": res["page_count"],
            "table_count": res["table_count"],
            "image_count": res["image_count"],
            "multi_column_pages": ";".join(map(str, res["multi_column_pages"])),
            "expected": ";".join(sorted(expected)),
            "predicted": ";".join(sorted(predicted)),
            "exact_match": expected == predicted,
        })
        for d in ALL_DEFECT_CODES:
            in_e = d in expected
            in_p = d in predicted
            if in_e and in_p:
                counts[d]["tp"] += 1
            elif (not in_e) and in_p:
                counts[d]["fp"] += 1
            elif in_e and (not in_p):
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
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
        f1s.append(f1)
        metrics[d] = {**c, "precision": round(p, 4), "recall": round(r, 4), "f1": round(f1, 4)}

    micro_p = tot_tp / (tot_tp + tot_fp) if (tot_tp + tot_fp) else 0.0
    micro_r = tot_tp / (tot_tp + tot_fn) if (tot_tp + tot_fn) else 0.0
    micro_f1 = (2 * micro_p * micro_r / (micro_p + micro_r)) if (micro_p + micro_r) else 0.0

    # Baseline monotonicity check
    mono = {
        "hello": evaluate_ats_resume("hello", page_count=1)["parseability_score"],
        "empty": evaluate_ats_resume("", page_count=1)["parseability_score"],
        "clean_median": sorted(r["parseability_score"] for r in rows if not r["expected"])[8],
    }

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with (RAW_DIR / "e1_synthetic_cases.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    summary = {
        "experiment": "E1_synthetic",
        "seed": SEED,
        "total_pdfs": len(cases),
        "exact_match_cases": sum(1 for r in rows if r["exact_match"]),
        "metrics_by_defect": metrics,
        "micro": {"tp": tot_tp, "fp": tot_fp, "fn": tot_fn, "tn": tot_tn, "precision": round(micro_p, 4), "recall": round(micro_r, 4), "f1": round(micro_f1, 4)},
        "macro_f1": round(sum(f1s) / len(f1s), 4),
        "monotonicity": mono,
        "note": "External human-made Word/Canva/LaTeX PDFs (N>=20, REQUIRED) NOT YET SUPPLIED.",
    }
    (RAW_DIR / "e1_synthetic_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
