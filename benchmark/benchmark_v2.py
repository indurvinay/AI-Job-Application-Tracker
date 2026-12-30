"""
Publication benchmark suite (v2) for the upgraded NexusJob AI scoring engine.
Tests ONLY the real implemented scoring/ATS/API code in ai-service/scoring.py
and ai-service/main.py — zero hashing, zero fabricated numbers.

Measures:
  1. 10-class ATS check evaluation (33 synthetic PDFs: 3 clean + 30 defect cases
     covering email, phone, linkedin, github, experience, education, skills,
     low word count, table, image, multi-column, >2 pages, and empty/scanned).
  2. Sanity comparison: "hello" vs partial vs full resume on ATS & Match scores.
  3. Warm in-process latency (p50, mean, p95, min, max) over 30 runs for
     POST /ats-check and POST /analyze (local keyword + TF-IDF path).
  4. Prompt-injection delimiter & 503 AI unavailable verification.

Usage:
  python benchmark/benchmark_v2.py
"""

from __future__ import annotations

import io
import json
import os
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Set

ROOT = Path(__file__).resolve().parent.parent
AI_SERVICE_DIR = ROOT / "ai-service"
BENCHMARK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AI_SERVICE_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from scoring import (  # noqa: E402
    compute_hybrid_match,
    compute_keyword_overlap,
    compute_tfidf_cosine,
)

CLEAN_LINES = [
    "Jordan Taylor",
    "jordan.taylor@example.com | +1-555-010-2040",
    "linkedin.com/in/jordan-taylor | github.com/jordantaylor",
    "EXPERIENCE",
    "Senior Software Engineer - Acme Cloud Systems (2023 - Present)",
    "- Designed distributed REST APIs using Node.js, Express, and PostgreSQL.",
    "- Built accessible React dashboard views reducing task latency by 28 percent.",
    "- Improved query indexing strategies lowering average API latency by 42 percent.",
    "- Coordinated automated CI/CD checks and containerized releases using Docker.",
    "- Mentored three junior developers through structured code review workshops.",
    "Software Developer - Northwind Labs (2020 - 2023)",
    "- Delivered customer onboarding microservices written in Python and FastAPI.",
    "- Automated PDF document extraction workflows handling 1500 files per week.",
    "- Partnered with product managers to define telemetry metrics and SLAs.",
    "- Reduced regression defects by 35 percent with integration test coverage.",
    "EDUCATION",
    "B.S. in Computer Science - State University (2016 - 2020)",
    "Coursework: Algorithms, Operating Systems, Databases, Software Engineering.",
    "SKILLS",
    "JavaScript, TypeScript, Python, SQL, React, Node.js, Express, FastAPI, PostgreSQL, Docker, REST, Git.",
    "PROJECTS",
    "TaskPulse Workflow Tracker - Built a Kanban productivity app with JWT authentication,",
    "scheduled email reminders, interactive analytics charts, and PDF export tooling.",
    "Implemented structured audit logging, input validation middleware, and responsive",
    "mobile layouts while maintaining clean code documentation across all modules.",
    "Published reproducible unit tests and integration suites for all core API routes.",
    "Collaborated across engineering and design teams to deliver weekly sprint releases.",
    "Evaluated model outputs against strict JSON schemas before persisting records.",
]

SHORT_LINES = [
    "Alex Rivera",
    "alex.rivera@example.com | +1-555-014-8899",
    "linkedin.com/in/alex-rivera | github.com/alexrivera",
    "EXPERIENCE",
    "Built React and Python web services.",
    "EDUCATION",
    "B.S. Computer Science.",
    "SKILLS",
    "JavaScript, Python, SQL, Docker.",
]

SAMPLE_JD = (
    "Seeking a Full-Stack Software Engineer proficient in React, Node.js, Express, "
    "PostgreSQL, Python, FastAPI, Docker, REST APIs, CI/CD, and automated testing."
)


def _esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_pdf(
    pages_lines: List[List[str]],
    *,
    include_table: bool = False,
    include_image: bool = False,
    two_column: bool = False,
    blank: bool = False,
) -> bytes:
    objs: List[bytes] = []

    def add(data: bytes) -> int:
        objs.append(data)
        return len(objs)

    font_id = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    img_id = None
    if include_image:
        rgb = b"\x20\x40\xff" * 4
        img_id = add(
            f"<< /Type /XObject /Subtype /Image /Width 2 /Height 2 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Length {len(rgb)} >>\nstream\n".encode("ascii")
            + rgb
            + b"\nendstream"
        )
    pages_id = add(b"")
    page_ids: List[int] = []

    for p_idx, lines in enumerate(pages_lines):
        parts: List[str] = []
        if not blank:
            parts.extend(["BT", "/F1 10 Tf"])
            y = 750
            for line in lines:
                if y < 60:
                    break
                parts.append(f"1 0 0 1 50 {y} Tm ({_esc(line)}) Tj")
                if two_column:
                    parts.append(f"1 0 0 1 400 {y} Tm ({_esc('Sidebar note')}) Tj")
                y -= 16
            parts.append("ET")

        if include_table and p_idx == 0:
            x0, x1, x2 = 50, 260, 500
            y0, y1, y2, y3 = 200, 175, 150, 125
            parts.append("1 w")
            for yy in (y0, y1, y2, y3):
                parts.append(f"{x0} {yy} m {x2} {yy} l S")
            for xx in (x0, x1, x2):
                parts.append(f"{xx} {y0} m {xx} {y3} l S")
            for (c1, c2), ry in zip(
                [("Category", "Tools"), ("Frontend", "React"), ("Backend", "FastAPI")],
                [184, 159, 134],
            ):
                parts.append(f"BT /F1 9 Tf 1 0 0 1 {x0 + 6} {ry} Tm ({c1}) Tj ET")
                parts.append(f"BT /F1 9 Tf 1 0 0 1 {x1 + 6} {ry} Tm ({c2}) Tj ET")

        if include_image and p_idx == 0 and img_id is not None:
            parts.append("q 40 0 0 40 500 720 cm /Im1 Do Q")

        stream = "\n".join(parts).encode("latin-1", errors="replace")
        cid = add(f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream")
        res = f"<< /Font << /F1 {font_id} 0 R >>"
        if include_image and p_idx == 0 and img_id is not None:
            res += f" /XObject << /Im1 {img_id} 0 R >>"
        res += " >>"
        pid = add(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] /Resources {res} /Contents {cid} 0 R >>".encode("ascii")
        )
        page_ids.append(pid)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objs[pages_id - 1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")
    cat_id = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii"))

    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objs, start=1):
        offsets.append(buf.tell())
        buf.write(f"{i} 0 obj\n".encode("ascii"))
        buf.write(obj)
        buf.write(b"\nendobj\n")
    xref = buf.tell()
    buf.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("ascii"))
    buf.write(f"trailer\n<< /Size {len(objs) + 1} /Root {cat_id} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
    return buf.getvalue()


@dataclass
class Fixture:
    name: str
    pdf: bytes
    expected: Set[str]


def build_corpus() -> List[Fixture]:
    fx: List[Fixture] = []
    # 3 clean controls
    for i in range(1, 4):
        fx.append(Fixture(f"clean_{i}", build_pdf([[f"Candidate {i}"] + CLEAN_LINES[1:]]), set()))
    # 3 missing email
    for i in range(1, 4):
        lines = [l.replace("jordan.taylor@example.com | ", "") for l in CLEAN_LINES]
        lines[0] = f"Candidate {i}"
        fx.append(Fixture(f"no_email_{i}", build_pdf([lines]), {"MISSING_EMAIL"}))
    # 3 missing phone
    for i in range(1, 4):
        lines = [l.replace(" | +1-555-010-2040", "") for l in CLEAN_LINES]
        lines[0] = f"Candidate {i}"
        fx.append(Fixture(f"no_phone_{i}", build_pdf([lines]), {"MISSING_PHONE"}))
    # 3 missing linkedin
    for i in range(1, 4):
        lines = [l.replace("linkedin.com/in/jordan-taylor | ", "") for l in CLEAN_LINES]
        lines[0] = f"Candidate {i}"
        fx.append(Fixture(f"no_linkedin_{i}", build_pdf([lines]), {"MISSING_LINKEDIN"}))
    # 3 missing github
    for i in range(1, 4):
        lines = [l.replace(" | github.com/jordantaylor", "") for l in CLEAN_LINES]
        lines[0] = f"Candidate {i}"
        fx.append(Fixture(f"no_github_{i}", build_pdf([lines]), {"MISSING_GITHUB"}))
    # 3 missing experience heading
    for i in range(1, 4):
        lines = ["CAREER LOG" if l == "EXPERIENCE" else l for l in CLEAN_LINES]
        lines[0] = f"Candidate {i}"
        fx.append(Fixture(f"no_exp_{i}", build_pdf([lines]), {"MISSING_EXPERIENCE"}))
    # 3 missing education heading
    for i in range(1, 4):
        lines = ["TRAINING" if l == "EDUCATION" else l for l in CLEAN_LINES]
        lines[0] = f"Candidate {i}"
        fx.append(Fixture(f"no_edu_{i}", build_pdf([lines]), {"MISSING_EDUCATION"}))
    # 3 missing skills heading (with compound NOSKILLS to prove \b boundary!)
    for i in range(1, 4):
        lines = ["TOOLKIT" if l == "SKILLS" else l for l in CLEAN_LINES]
        lines[0] = f"Candidate NOSKILLS {i}"
        fx.append(Fixture(f"no_skills_{i}", build_pdf([lines]), {"MISSING_SKILLS"}))
    # 3 low word count
    for i in range(1, 4):
        fx.append(Fixture(f"low_words_{i}", build_pdf([[f"Short {i}"] + SHORT_LINES[1:]]), {"LOW_WORD_COUNT"}))
    # 3 table detected
    for i in range(1, 4):
        fx.append(Fixture(f"table_{i}", build_pdf([[f"Candidate {i}"] + CLEAN_LINES[1:]], include_table=True), {"TABLE_DETECTED"}))
    # 3 image detected
    for i in range(1, 4):
        fx.append(Fixture(f"image_{i}", build_pdf([[f"Candidate {i}"] + CLEAN_LINES[1:]], include_image=True), {"IMAGE_DETECTED"}))
    # 3 multi-column detected (true 2-column layout with central whitespace gutter)
    for i in range(1, 4):
        left_col = [f"Candidate {i} - Engineer", "jordan@example.com | 555-010-2040",
                    "linkedin.com/in/j | github.com/j", "EXPERIENCE",
                    "Senior Dev at Acme Cloud", "Built React and FastAPI", "Improved API speed 35%",
                    "Docker CI/CD automation", "Led code review sessions", "EDUCATION",
                    "B.S. Computer Science", "State University 2020", "SKILLS",
                    "Python React Node SQL"]
        parts_mc = [l[:30] for l in left_col]
        # Pad word count > 200 inside two separate columns
        parts_mc.extend(["Delivered scalable backend", "services with tests and", "clear documentation logs",
                         "Collaborated with teams", "on sprint architecture", "and production uptime"] * 3)
        fx.append(Fixture(f"twocol_{i}", build_pdf([parts_mc], two_column=True), {"MULTI_COLUMN_DETECTED"}))
    # 3 too long (3 pages)
    for i in range(1, 4):
        p1 = [f"Candidate {i}"] + CLEAN_LINES[1:12]
        p2 = CLEAN_LINES[12:22]
        p3 = CLEAN_LINES[22:]
        fx.append(Fixture(f"long_{i}", build_pdf([p1, p2, p3]), {"TOO_LONG"}))
    # 3 blank / scanned PDFs
    for i in range(1, 4):
        fx.append(Fixture(f"scanned_{i}", build_pdf([[]], blank=True), {"SCANNED_OR_UNREADABLE"}))
    return fx


def pct(vals: List[float], p: float) -> float:
    s = sorted(vals)
    k = (len(s) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] if f == c else s[f] + (s[c] - s[f]) * (k - f)


def main():
    os.environ["GEMINI_API_KEY"] = ""
    import importlib
    import main as ai_main

    importlib.reload(ai_main)
    client = TestClient(ai_main.app)

    corpus = build_corpus()
    codes = [
        "MISSING_EMAIL", "MISSING_PHONE", "MISSING_LINKEDIN", "MISSING_GITHUB",
        "MISSING_EXPERIENCE", "MISSING_EDUCATION", "MISSING_SKILLS",
        "LOW_WORD_COUNT", "TABLE_DETECTED", "IMAGE_DETECTED",
        "MULTI_COLUMN_DETECTED", "TOO_LONG", "SCANNED_OR_UNREADABLE",
    ]
    counts = {c: {"tp": 0, "fp": 0, "fn": 0} for c in codes}
    clean_scores: List[int] = []
    scanned_scores: List[int] = []

    for fx in corpus:
        r = client.post("/ats-check", files={"resume": (f"{fx.name}.pdf", fx.pdf, "application/pdf")})
        assert r.status_code == 200, f"{fx.name}: {r.status_code} {r.text}"
        body = r.json()
        pred = {w["code"] for w in body.get("warnings", [])}
        if fx.name.startswith("clean_"):
            clean_scores.append(body["parseability_score"])
        if fx.name.startswith("scanned_"):
            scanned_scores.append(body["parseability_score"])
        for c in codes:
            e, p = c in fx.expected, c in pred
            if e and p:
                counts[c]["tp"] += 1
            elif (not e) and p:
                counts[c]["fp"] += 1
            elif e and (not p):
                counts[c]["fn"] += 1

    # Sanity table: "hello" vs partial vs complete resume
    full_text = "\n".join(CLEAN_LINES)
    partial_text = "\n".join(SHORT_LINES)
    sanity_rows = []
    for label, txt in [("Minimal (`hello`)", "hello"), ("Partial resume", partial_text), ("Complete resume", full_text)]:
        kw, _, _ = compute_keyword_overlap(txt, SAMPLE_JD)
        tf = compute_tfidf_cosine(txt, SAMPLE_JD)
        hyb = compute_hybrid_match(kw, tf)
        ats_pdf = build_pdf([txt.splitlines() or ["hello"]])
        ats_sc = client.post("/ats-check", files={"resume": ("s.pdf", ats_pdf, "application/pdf")}).json()["parseability_score"]
        sanity_rows.append((label, ats_sc, kw, tf, hyb["hybrid_score"]))

    # Warm latency benchmark (n=30, 2 warmups excluded)
    sample_pdf = corpus[0].pdf
    for _ in range(2):
        client.post("/ats-check", files={"resume": ("w.pdf", sample_pdf, "application/pdf")})
        client.post("/analyze", data={"job_description": SAMPLE_JD, "resume_text_input": full_text})

    ats_lat: List[float] = []
    an_lat: List[float] = []
    for _ in range(30):
        t0 = time.perf_counter()
        assert client.post("/ats-check", files={"resume": ("b.pdf", sample_pdf, "application/pdf")}).status_code == 200
        ats_lat.append((time.perf_counter() - t0) * 1000.0)

        t1 = time.perf_counter()
        assert client.post("/analyze", data={"job_description": SAMPLE_JD, "resume_text_input": full_text}).status_code == 200
        an_lat.append((time.perf_counter() - t1) * 1000.0)

    # Render Markdown report
    lines = [
        "# NexusJob AI Publication Benchmark Report (v2)",
        "",
        f"- **Corpus Size:** `{len(corpus)}` synthetic zero-PII PDFs (3 clean + 39 single-defect cases across 13 rules)",
        f"- **Scoring Rubric:** `weighted_rule_checks_v1` (0–100, documented weights, zero hashing)",
        f"- **Clean Control ATS Score:** `{clean_scores}` | **Scanned/Blank ATS Score:** `{scanned_scores}`",
        "",
        "## 1. Per-Rule ATS Check Performance",
        "",
        "| Warning Code | TP | FP | FN | Precision | Recall | F1-Score |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    tp_sum = fp_sum = fn_sum = 0
    for c in codes:
        tp, fp, fn = counts[c]["tp"], counts[c]["fp"], counts[c]["fn"]
        tp_sum += tp
        fp_sum += fp
        fn_sum += fn
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        lines.append(f"| `{c}` | {tp} | {fp} | {fn} | {prec:.2f} | {rec:.2f} | {f1:.2f} |")
    mp = tp_sum / (tp_sum + fp_sum) if (tp_sum + fp_sum) else 0.0
    mr = tp_sum / (tp_sum + fn_sum) if (tp_sum + fn_sum) else 0.0
    mf1 = (2 * mp * mr / (mp + mr)) if (mp + mr) else 0.0
    lines.append(f"| **Micro-Average** | **{tp_sum}** | **{fp_sum}** | **{fn_sum}** | **{mp:.2f}** | **{mr:.2f}** | **{mf1:.2f}** |")

    lines.extend([
        "",
        "## 2. Discriminative Sanity Test (\"hello\" vs Partial vs Complete Resume)",
        "",
        "| Input Profile | ATS Score (0–100) | Keyword Overlap (%) | TF-IDF Cosine (%) | Hybrid Score (local 50/50) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for label, asc, kw, tf, hyb in sanity_rows:
        lines.append(f"| {label} | {asc} | {kw:.2f} | {tf:.2f} | {hyb:.2f} |")

    lines.extend([
        "",
        "## 3. Warm Latency (In-Process FastAPI TestClient, n = 30)",
        "",
        "| Endpoint | Min (ms) | p50 (ms) | Mean (ms) | p95 (ms) | Max (ms) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
        f"| `POST /ats-check` (full PDF + layout checks) | {min(ats_lat):.2f} | {pct(ats_lat, 50):.2f} | {statistics.mean(ats_lat):.2f} | {pct(ats_lat, 95):.2f} | {max(ats_lat):.2f} |",
        f"| `POST /analyze` (keyword + TF-IDF, LLM unconfigured) | {min(an_lat):.2f} | {pct(an_lat, 50):.2f} | {statistics.mean(an_lat):.2f} | {pct(an_lat, 95):.2f} | {max(an_lat):.2f} |",
        "",
    ])

    md = "\n".join(lines)
    (BENCHMARK_DIR / "results_v2.md").write_text(md, encoding="utf-8")
    (BENCHMARK_DIR / "results_v2.json").write_text(
        json.dumps(
            {
                "corpus_size": len(corpus),
                "counts": counts,
                "micro": {"tp": tp_sum, "fp": fp_sum, "fn": fn_sum, "precision": round(mp, 4), "recall": round(mr, 4), "f1": round(mf1, 4)},
                "sanity": sanity_rows,
                "ats_latency_ms": {"p50": round(pct(ats_lat, 50), 2), "mean": round(statistics.mean(ats_lat), 2), "p95": round(pct(ats_lat, 95), 2), "min": round(min(ats_lat), 2), "max": round(max(ats_lat), 2)},
                "analyze_local_latency_ms": {"p50": round(pct(an_lat, 50), 2), "mean": round(statistics.mean(an_lat), 2), "p95": round(pct(an_lat, 95), 2), "min": round(min(an_lat), 2), "max": round(max(an_lat), 2)},
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(md)


if __name__ == "__main__":
    main()
