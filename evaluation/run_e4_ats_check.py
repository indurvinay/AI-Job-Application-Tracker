"""
E4 (RQ4) — /api/ai/ats-check ONLY (ZERO Gemini API calls).
Tests the FULL authenticated gateway path:
  Client -> Express 5 (JWT, RATE_LIMIT_AI_MAX=1000) -> FastAPI (X-Service-Key) -> pdfplumber

Runs:
  - 10 initial requests immediately after starting fresh local servers (median & max reported, NOT p95)
  - 30 warm requests at concurrency 1, 5, and 10 (p50, p95, min, max, error %, valid JSON %)

Outputs:
  paper_evidence/raw/e4_ats_check_raw.csv
  paper_evidence/raw/e4_ats_check_summary.json
"""

from __future__ import annotations

import concurrent.futures
import csv
import io
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "paper_evidence" / "raw"

AI_PORT = 18000
BE_PORT = 15000
SHARED_SERVICE_KEY = "e4_local_service_key_only"
JWT_SECRET = "e4_local_jwt_secret_only"
TEST_RATE_LIMIT = 1000


def build_sample_pdf() -> bytes:
    lines = [
        "E4 BENCHMARK RESUME",
        "bench@example.org | +91 98765 43210 | linkedin.com/in/bench-e4 | github.com/benche4",
        "EXPERIENCE",
        "Software Engineer - Example Systems (2022 - Present)",
    ] + [
        "- Built reliable backend APIs, automated tests, and database indexing workflows."
        for _ in range(14)
    ] + [
        "EDUCATION",
        "B.Tech in Computer Science - Example University (2018 - 2022)",
        "SKILLS",
        "Python, FastAPI, Node.js, Express, React, PostgreSQL, Docker, SQL, Git, REST",
    ]
    parts = ["BT", "/F1 9 Tf"]
    y = 750
    for ln in lines:
        esc = ln.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        parts.append(f"1 0 0 1 48 {y} Tm ({esc}) Tj")
        y -= 16
    parts.append("ET")
    stream = "\n".join(parts).encode("latin-1")
    objs = [
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 1 0 R >> >> /Contents 4 0 R >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream",
        b"<< /Type /Catalog /Pages 2 0 R >>",
    ]
    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offs = [0]
    for i, o in enumerate(objs, 1):
        offs.append(buf.tell())
        buf.write(f"{i} 0 obj\n".encode("ascii") + o + b"\nendobj\n")
    xr = buf.tell()
    buf.write(f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode("ascii"))
    for o in offs[1:]:
        buf.write(f"{o:010d} 00000 n \n".encode("ascii"))
    buf.write(f"trailer\n<< /Size {len(objs)+1} /Root 5 0 R >>\nstartxref\n{xr}\n%%EOF\n".encode("ascii"))
    return buf.getvalue()


def percentile(vals, p):
    s = sorted(vals)
    if not s:
        return 0.0
    k = (len(s) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] if f == c else s[f] + (s[c] - s[f]) * (k - f)


def wait_for(url: str, timeout: float = 20.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = requests.get(url, timeout=2)
            if r.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(0.3)
    raise RuntimeError(f"Timed out waiting for {url}")


def mint_jwt() -> str:
    cmd = f"const jwt=require('jsonwebtoken'); console.log(jwt.sign({{userId:1}}, '{JWT_SECRET}'));"
    out = subprocess.check_output(
        ["node", "-e", cmd],
        cwd=str(ROOT / "backend"),
        text=True,
    ).strip()
    return out


def send_one(url: str, token: str, pdf_bytes: bytes, phase: str, concurrency: int, idx: int) -> dict:
    t0 = time.perf_counter()
    status = 0
    valid_json = False
    err = ""
    try:
        r = requests.post(
            url,
            headers={"Authorization": f"Bearer {token}"},
            files={"resume": ("e4.pdf", pdf_bytes, "application/pdf")},
            timeout=35,
        )
        status = r.status_code
        if status == 200:
            payload = r.json()
            valid_json = isinstance(payload.get("atsCheck", {}).get("parseability_score"), (int, float))
        else:
            err = r.text[:160]
    except Exception as exc:
        err = str(exc)[:160]
    ms = (time.perf_counter() - t0) * 1000.0
    return {
        "phase": phase,
        "concurrency": concurrency,
        "idx": idx,
        "status_code": status,
        "valid_json": valid_json,
        "latency_ms": round(ms, 2),
        "error": err,
    }


def summarize(rows: list[dict], is_small_n: bool) -> dict:
    lats = [r["latency_ms"] for r in rows if r["status_code"] == 200]
    errs = sum(1 for r in rows if r["status_code"] != 200)
    valid = sum(1 for r in rows if r["valid_json"])
    n = len(rows)
    base = {
        "n": n,
        "error_rate_pct": round(100.0 * errs / n, 2) if n else 0.0,
        "valid_json_rate_pct": round(100.0 * valid / n, 2) if n else 0.0,
        "median_ms": round(statistics.median(lats), 2) if lats else None,
        "max_ms": round(max(lats), 2) if lats else None,
    }
    if not is_small_n:
        base["min_ms"] = round(min(lats), 2) if lats else None
        base["p95_ms"] = round(percentile(lats, 95), 2) if lats else None
    return base


def main():
    pdf_bytes = build_sample_pdf()
    token = mint_jwt()
    ai_env = os.environ.copy()
    ai_env["GEMINI_API_KEY"] = ""  # guarantee ZERO Gemini calls
    ai_env["SERVICE_API_KEY"] = SHARED_SERVICE_KEY

    be_env = os.environ.copy()
    be_env["PORT"] = str(BE_PORT)
    be_env["AI_SERVICE_URL"] = f"http://127.0.0.1:{AI_PORT}"
    be_env["SERVICE_API_KEY"] = SHARED_SERVICE_KEY
    be_env["JWT_SECRET"] = JWT_SECRET
    be_env["RATE_LIMIT_AI_MAX"] = str(TEST_RATE_LIMIT)
    be_env["ALLOW_OUTBOUND_EMAIL"] = "false"
    be_env["VERCEL"] = "1"  # prevents cron startup; we spawn explicit listener below
    be_env["DATABASE_URL"] = "postgresql://unused:unused@127.0.0.1:1/unused"

    ai_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(AI_PORT)],
        cwd=str(ROOT / "ai-service"),
        env=ai_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    be_script = (
        f"const app=require('./src/index.js'); "
        f"app.listen({BE_PORT}, '127.0.0.1', () => console.log('E4_BE_READY'));"
    )
    be_proc = subprocess.Popen(
        ["node", "-e", be_script],
        cwd=str(ROOT / "backend"),
        env=be_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    raw_rows: list[dict] = []
    try:
        wait_for(f"http://127.0.0.1:{AI_PORT}/")
        wait_for(f"http://127.0.0.1:{BE_PORT}/api/health")
        endpoint = f"http://127.0.0.1:{BE_PORT}/api/ai/ats-check"

        # 10 cold-style initial requests immediately after fresh server boot
        cold_rows = [send_one(endpoint, token, pdf_bytes, "initial_10", 1, i + 1) for i in range(10)]
        raw_rows.extend(cold_rows)

        # 30 warm requests each at concurrency 1, 5, 10
        conc_summaries = {}
        for conc in (1, 5, 10):
            with concurrent.futures.ThreadPoolExecutor(max_workers=conc) as ex:
                futs = [ex.submit(send_one, endpoint, token, pdf_bytes, f"warm_c{conc}", conc, i + 1) for i in range(30)]
                c_rows = [f.result() for f in concurrent.futures.as_completed(futs)]
            raw_rows.extend(c_rows)
            conc_summaries[f"c{conc}"] = summarize(c_rows, is_small_n=False)

        summary = {
            "experiment": "E4_ats_check_only",
            "path_tested": "Client -> Express 5 (JWT) -> FastAPI (X-Service-Key) -> pdfplumber",
            "gemini_calls_made": 0,
            "test_rate_limit_ai_max": TEST_RATE_LIMIT,
            "production_rate_limit_ai_max": 60,
            "initial_10_note": "first 10 calls after one boot (NOT cold starts; report median and max, NOT p95).",
            "queueing_explanation_status": "UNTESTED — single-worker synchronous pdfplumber hypothesis has not been tested against multi-worker Uvicorn.",
            "initial_10": summarize(cold_rows, is_small_n=True),
            "warm_30_by_concurrency": conc_summaries,
        }

        RAW_DIR.mkdir(parents=True, exist_ok=True)
        with (RAW_DIR / "e4_ats_check_raw.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(raw_rows[0].keys()))
            w.writeheader()
            w.writerows(raw_rows)
        (RAW_DIR / "e4_ats_check_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(json.dumps(summary, indent=2))
    finally:
        ai_proc.terminate()
        be_proc.terminate()
        try:
            ai_proc.wait(timeout=5)
        except Exception:
            ai_proc.kill()
        try:
            be_proc.wait(timeout=5)
        except Exception:
            be_proc.kill()


if __name__ == "__main__":
    main()
