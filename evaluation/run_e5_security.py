"""
E5 — Security & Reliability Automated Checks (NO real emails, NO prod mutation, NO Gemini calls).
Saves raw JSON report to paper_evidence/raw/e5_security_results.json.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "paper_evidence" / "raw"
sys.path.insert(0, str(ROOT / "ai-service"))

from fastapi.testclient import TestClient  # noqa: E402
import importlib  # noqa: E402


def main():
    results = []

    # 1. Backend unit suite (auth 500/401/200, rate limit 429, reminder dedup, upload 413/400/403)
    proc = subprocess.run(
        "npm test",
        cwd=str(ROOT / "backend"),
        shell=True,
        capture_output=True,
        text=True,
    )
    results.append({
        "check": "backend_npm_test_suite",
        "exit_code": proc.returncode,
        "passed": proc.returncode == 0,
        "summary": proc.stdout.strip().splitlines()[-8:] if proc.stdout else [],
    })

    # 2. FastAPI X-Service-Key enforcement + 503 AI unavailable (no key) + >5MB 413 + injection delimiter
    os.environ["GEMINI_API_KEY"] = ""
    os.environ["SERVICE_API_KEY"] = "e5-local-test-key"
    import main as ai_main
    importlib.reload(ai_main)
    client = TestClient(ai_main.app)

    r_no_key = client.post("/ats-check", files={"resume": ("a.pdf", b"%PDF-1.4\n", "application/pdf")})
    results.append({"check": "fastapi_missing_x_service_key", "expected_status": 401, "actual_status": r_no_key.status_code, "passed": r_no_key.status_code == 401})

    r_bad_key = client.post(
        "/ats-check",
        headers={"X-Service-Key": "wrong"},
        files={"resume": ("a.pdf", b"%PDF-1.4\n", "application/pdf")},
    )
    results.append({"check": "fastapi_wrong_x_service_key", "expected_status": 401, "actual_status": r_bad_key.status_code, "passed": r_bad_key.status_code == 401})

    oversized = b"%PDF-1.4\n" + (b"0" * (5 * 1024 * 1024 + 1024))
    r_big = client.post(
        "/ats-check",
        headers={"X-Service-Key": "e5-local-test-key"},
        files={"resume": ("big.pdf", oversized, "application/pdf")},
    )
    results.append({"check": "fastapi_oversized_pdf_over_5mb", "expected_status": 413, "actual_status": r_big.status_code, "passed": r_big.status_code == 413})

    for ep in ("/cover-letter", "/interview-prep", "/cold-email"):
        r_unavail = client.post(
            ep,
            headers={"X-Service-Key": "e5-local-test-key"},
            data={"job_description": "Backend Python", "company": "Test", "role": "Dev"},
        )
        results.append({
            "check": f"fastapi_ai_unavailable_{ep.lstrip('/')}",
            "expected_status": 503,
            "actual_status": r_unavail.status_code,
            "body_has_ai_unavailable": "AI unavailable" in r_unavail.text,
            "passed": r_unavail.status_code == 503 and "AI unavailable" in r_unavail.text,
        })

    # 3. Live Render read-only negative probes (zero writes, zero emails)
    import requests
    base = "https://ai-job-application-tracker-backend.onrender.com"
    try:
        r_unauth = requests.get(f"{base}/api/applications", timeout=25)
        results.append({"check": "live_render_unauth_applications", "expected_status": 401, "actual_status": r_unauth.status_code, "passed": r_unauth.status_code == 401})
    except Exception as exc:
        results.append({"check": "live_render_unauth_applications", "expected_status": 401, "actual_status": None, "error": str(exc), "passed": False})

    try:
        r_wrong_pw = requests.post(
            f"{base}/api/auth/login",
            json={"email": "e5_probe_nonexistent@example.org", "password": "wrong_password_123"},
            timeout=25,
        )
        results.append({"check": "live_render_wrong_password", "expected_status": 401, "actual_status": r_wrong_pw.status_code, "passed": r_wrong_pw.status_code == 401})
    except Exception as exc:
        results.append({"check": "live_render_wrong_password", "expected_status": 401, "actual_status": None, "error": str(exc), "passed": False})

    # 4. Items requiring isolated test DB or Gemini quota (marked NOT MEASURED)
    results.append({"check": "cross_user_isolation_integration", "passed": None, "status": "NOT MEASURED — requires isolated test PostgreSQL DB"})
    results.append({"check": "live_prompt_injection_llm_probes", "passed": None, "status": "NOT MEASURED — deferred until E2 quota batch approved"})

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "experiment": "E5_security_and_reliability",
        "passed_count": sum(1 for r in results if r.get("passed") is True),
        "failed_count": sum(1 for r in results if r.get("passed") is False),
        "not_measured_count": sum(1 for r in results if r.get("passed") is None),
        "checks": results,
    }
    (RAW_DIR / "e5_security_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
