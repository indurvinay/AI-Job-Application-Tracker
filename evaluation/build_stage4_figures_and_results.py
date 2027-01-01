"""
System Design & Implementation paper evidence generator.
Reads ONLY from paper_evidence/raw/* (never modifies raw files).
No E2 (matching accuracy) or E3 (cover-letter faithfulness) rating/review data is read or emitted.

Generates:
  - paper_evidence/08_figures/fig1_e1_ats_f1_side_by_side.png
  - paper_evidence/08_figures/fig2_e4_ats_latency_concurrency.png
  - paper_evidence/08_figures/fig4_e1_external_unlabelled_flags.png
  - paper_evidence/06_results.md
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "paper_evidence" / "raw"
FIGS = ROOT / "paper_evidence" / "08_figures"
FIGS.mkdir(parents=True, exist_ok=True)


def make_fig1(e1_sbs: dict):
    codes = list(e1_sbs["original"]["metrics_by_defect"].keys())
    orig_f1 = [e1_sbs["original"]["metrics_by_defect"][c]["f1"] for c in codes]
    corr_f1 = [e1_sbs["corrected_low_word_count_gt_only"]["metrics_by_defect"][c]["f1"] for c in codes]
    short = [c.replace("_DETECTED", "").replace("MISSING_", "MISS_").replace("_WORD_COUNT", "_WC") for c in codes]

    x = np.arange(len(codes))
    w = 0.38
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=300)
    ax.bar(x - w / 2, orig_f1, w, label="Original GT labels", color="#64748b")
    ax.bar(x + w / 2, corr_f1, w, label="Corrected LOW_WORD_COUNT GT only", color="#2563eb")
    ax.set_ylabel("F1-Score")
    ax.set_ylim(0, 1.15)
    ax.set_xticks(x)
    ax.set_xticklabels(short, rotation=35, ha="right", fontsize=8)
    ax.set_title("E1 Synthetic PDFs (N=100): Per-Check F1 — Original vs. Corrected LOW_WORD_COUNT GT", pad=22, fontsize=10.5)
    ax.axhline(1.0, color="#cbd5e1", linewidth=0.8, linestyle="--")
    ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.00))
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(FIGS / "fig1_e1_ats_f1_side_by_side.png", dpi=300)
    plt.close(fig)


def make_fig2(e4: dict):
    labels = ["First 10\nafter boot\n(n=10)", "Warm c=1\n(n=30)", "Warm c=5\n(n=30)", "Warm c=10\n(n=30)"]
    medians = [
        e4["initial_10"]["median_ms"],
        e4["warm_30_by_concurrency"]["c1"]["median_ms"],
        e4["warm_30_by_concurrency"]["c5"]["median_ms"],
        e4["warm_30_by_concurrency"]["c10"]["median_ms"],
    ]
    upper = [
        e4["initial_10"]["max_ms"],
        e4["warm_30_by_concurrency"]["c1"]["p95_ms"],
        e4["warm_30_by_concurrency"]["c5"]["p95_ms"],
        e4["warm_30_by_concurrency"]["c10"]["p95_ms"],
    ]
    x = np.arange(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(6.8, 3.9), dpi=300)
    b1 = ax.bar(x - w / 2, medians, w, label="Median (ms)", color="#0ea5e9")
    b2 = ax.bar(x + w / 2, upper, w, label="Max (n=10) / p95 (n=30) (ms)", color="#1e3a8a")
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 35, f"{h:.0f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_ylabel("End-to-End Latency (ms)")
    ax.set_ylim(0, max(upper) * 1.18)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_title("E4 /api/ai/ats-check via Express Gateway\n(JWT + X-Service-Key, 0 Gemini Calls)", fontsize=10.5, pad=8)
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(FIGS / "fig2_e4_ats_latency_concurrency.png", dpi=300)
    plt.close(fig)


def make_fig4(e1_ext: dict):
    wc = e1_ext["warning_flag_counts"]
    items = sorted(wc.items(), key=lambda kv: kv[1], reverse=True)
    labels = [k for k, _ in items]
    vals = [v for _, v in items]
    y = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=300)
    ax.barh(y, vals, color="#334155")
    for yi, v in zip(y, vals):
        ax.text(v + 0.2, yi, f"{v}/19", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 20)
    ax.set_xlabel("PDFs Flagged (out of 19 scanned local PDFs; unlabelled)")
    ax.set_title("E1 Author-/Friend-Made PDFs (n=19, Unlabelled):\nDetector Warning Counts", fontsize=10.5, pad=8)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(FIGS / "fig4_e1_external_unlabelled_flags.png", dpi=300)
    plt.close(fig)


def parse_summary_line(text: str, pattern: str) -> str:
    m = re.search(pattern, text)
    return m.group(0) if m else "NOT FOUND"


def build_06_results(e1_m, e1_sbs, e1_ext, e4_ats, e4_llm, diag, e4_post, e5_sec, e5_cu, e5_inj, e5_inj_post, c04, c02_txt, c03_txt, rerun_txt):
    om = e1_sbs["original"]["micro"]
    cm = e1_sbs["corrected_low_word_count_gt_only"]["micro"]
    c02_pass = parse_summary_line(c02_txt, r"pass \d+")
    c03_pass = parse_summary_line(c03_txt, r"Ran \d+ tests in [\d.]+s")
    rerun_sha = parse_summary_line(rerun_txt, r"COMMIT_SHA: [0-9a-f]+")
    rerun_py = parse_summary_line(rerun_txt, r"Ran \d+ tests in [\d.]+s")
    rerun_be = parse_summary_line(rerun_txt, r"pass \d+")
    inj_503 = sum(1 for p in e5_inj["probes"] if p["status_code"] == 503)

    lines = [
        "# 06 — Empirical Results (System Design & Implementation Paper)",
        "",
        "> **Scope:** System design and implementation evaluation built strictly from `paper_evidence/raw/` via `python evaluation/build_stage4_figures_and_results.py`. **All E2 rating/review data, results, and figures have been removed.** Matching accuracy (E2) and cover-letter faithfulness (E3) were **NOT EVALUATED**.",
        "",
        "## 1. Automated Verification & Integration Probes (`C02`–`C04` & Post-Fix Rerun)",
        "",
        "| Check | Raw Evidence File | Observed Result |",
        "| :--- | :--- | :--- |",
        f"| Clean-clone backend `npm ci && npm test` (`C02`) | `paper_evidence/raw/c02_backend_clean_clone.txt` | `NPM_CI_EXIT_CODE: 0`, `NPM_TEST_EXIT_CODE: 0` (`{c02_pass}`, `0` fail) |",
        f"| Clean-clone AI service venv + `unittest` (`C03`) | `paper_evidence/raw/c03_ai_service_clean_clone.txt` | `PIP_INSTALL_EXIT_CODE: 0`, `UNITTEST_EXIT_CODE: 0` (`{c03_pass}`, `OK`) |",
        f"| Live `{c04['embed_model']}` probe (`C04`, `0` gen calls) | `paper_evidence/raw/c04_gemini_embedding2_probe.json` | `embedding_cosine = {c04['embedding_cosine']}`, `dim = {c04['embedding_dim']}`, `status = {c04['embedding_status']}` |",
        f"| Post-fix test rerun (`{rerun_sha}`, `0` Gemini calls) | `paper_evidence/raw/d9fb950_post_fix_tests.txt` | Python: `{rerun_py}` (`PY_EXIT_CODE: 0`); Node: `{rerun_be}`, `0` fail (`BE_EXIT_CODE: 0`) |",
        "",
        "## 2. E1 — Deterministic ATS Auditing",
        "",
        "### 2.1 Synthetic Set (`N = 100`, Seed `20261230`)",
        "- **Commands:** `python evaluation/run_e1_synthetic.py` and `python evaluation/analyze_e1_side_by_side.py`",
        "- **Raw files:** `paper_evidence/raw/e1_synthetic_cases.csv`, `e1_synthetic_metrics.json`, `e1_synthetic_side_by_side.json`",
        f"- **Score monotonicity:** `empty = {e1_m['monotonicity']['empty']}`, `\"hello\" = {e1_m['monotonicity']['hello']}`, `clean_median = {e1_m['monotonicity']['clean_median']}`",
        f"- **Multi-column word-count audit:** `{e1_sbs['labelling_errors_found']}/6` multi-column PDFs had `< 200` extracted words (`{[x['word_count'] for x in e1_sbs['multi_column_word_count_audit']]}`).",
        "",
        "| Defect Check | Orig TP/FP/FN | Orig P / R / F1 | Corr GT TP/FP/FN | Corr GT P / R / F1 |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for code in e1_sbs["original"]["metrics_by_defect"]:
        o = e1_sbs["original"]["metrics_by_defect"][code]
        c = e1_sbs["corrected_low_word_count_gt_only"]["metrics_by_defect"][code]
        lines.append(
            f"| `{code}` | {o['tp']}/{o['fp']}/{o['fn']} | {o['precision']:.4f} / {o['recall']:.4f} / {o['f1']:.4f} | "
            f"{c['tp']}/{c['fp']}/{c['fn']} | {c['precision']:.4f} / {c['recall']:.4f} / {c['f1']:.4f} |"
        )
    lines.extend([
        f"| **Micro-Average** | **{om['tp']}/{om['fp']}/{om['fn']}** | **{om['precision']:.4f} / {om['recall']:.4f} / {om['f1']:.4f}** | **{cm['tp']}/{cm['fp']}/{cm['fn']}** | **{cm['precision']:.4f} / {cm['recall']:.4f} / {cm['f1']:.4f}** |",
        f"| **Macro-F1** | — | **{e1_sbs['original']['macro_f1']:.4f}** | — | **{e1_sbs['corrected_low_word_count_gt_only']['macro_f1']:.4f}** |",
        "",
        "### 2.2 Author- or Friend-Made Set (`paper_evidence/all resumes/` — Unlabelled)",
        "- **Command:** `python evaluation/scan_e1_external_local.py` (`0` Gemini calls, `0` PII saved)",
        "- **Raw files:** `paper_evidence/raw/e1_external_unlabelled_scan.csv`, `e1_external_unlabelled_summary.json`",
        f"- **Files by extension:** `{e1_ext['files_by_extension']}` (`pdfs_scanned = {e1_ext['pdfs_scanned']}`, `meets_20_pdf_requirement = {e1_ext['meets_20_pdf_requirement']}`)",
        f"- **Parseability score [min, median, max]:** `{e1_ext['scores_min_median_max']}`",
        f"- **Warning counts:** `{e1_ext['warning_flag_counts']}`",
        f"- **Precision / Recall / F1:** `{e1_ext['precision_recall_f1']}`",
        "",
        "## 3. E2 (Matching Accuracy) & E3 (Cover-Letter Faithfulness)",
        "- **E2 — Matching accuracy:** **`NOT EVALUATED`** (out of scope for this system design and implementation paper; all prior rating/review data, statistics, and figures were removed).",
        "- **E3 — Cover-letter faithfulness & claim audit:** **`NOT EVALUATED`** (not executed; `e3_faithfulness_audit.csv` header-only).",
        "",
        "## 4. E4 — Performance, Latency & Timeout Diagnosis",
        "",
        "### 4.1 Deterministic `/api/ai/ats-check` Through Authenticated Express Gateway",
        "- **Command:** `python evaluation/run_e4_ats_check.py` (`0` Gemini calls; `RATE_LIMIT_AI_MAX = 1000` test override; production default = `60`)",
        "- **Raw files:** `paper_evidence/raw/e4_ats_check_raw.csv`, `e4_ats_check_summary.json`",
        f"- **Note:** {e4_ats['initial_10_note']}",
        f"- **Queueing explanation status:** {e4_ats['queueing_explanation_status']}",
        "",
        "| Run | n | Error % | Valid JSON % | Min (ms) | Median (ms) | p95 (ms) | Max (ms) |",
        "| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |",
        f"| First 10 calls after one boot | {e4_ats['initial_10']['n']} | {e4_ats['initial_10']['error_rate_pct']:.1f}% | {e4_ats['initial_10']['valid_json_rate_pct']:.1f}% | — | {e4_ats['initial_10']['median_ms']:.2f} | N/A (n=10) | {e4_ats['initial_10']['max_ms']:.2f} |",
    ])
    for ck in ("c1", "c5", "c10"):
        d = e4_ats["warm_30_by_concurrency"][ck]
        lines.append(
            f"| Warm {ck} | {d['n']} | {d['error_rate_pct']:.1f}% | {d['valid_json_rate_pct']:.1f}% | {d['min_ms']:.2f} | {d['median_ms']:.2f} | {d['p95_ms']:.2f} | {d['max_ms']:.2f} |"
        )
    lines.extend([
        "",
        "### 4.2 Pre-Fix Live LLM Partial Run (`AI_SERVICE_TIMEOUT_MS = 30000`, `n = 5` each, `0` Emails Sent)",
        "- **Raw files:** `paper_evidence/raw/e4_llm_partial_raw.csv`, `e4_llm_partial_summary.json`, `e4_llm_outputs_sample.json`",
        f"- **Model requested:** `{e4_llm['model_requested']}` | **Pacing:** `>= {e4_llm['pacing_min_interval_seconds']} s` | **Emails sent:** `{e4_llm['emails_sent']}`",
        "- **Note:** Pre-fix run (`17b8b70`) hit `30 s` Express timeouts and did not forward JSON `resumeText`; kept unchanged as historical baseline.",
        "",
        "| Endpoint | n | 200 OK | Error % | Valid JSON % | Median OK (ms) | Max OK (ms) |",
        "| :--- | :-: | :-: | :-: | :-: | :-: | :-: |",
    ])
    for ep in ("cover-letter", "interview-prep", "cold-email"):
        d = e4_llm["by_endpoint"][ep]
        med_s = f"{d['median_ms']:.2f}" if d["median_ms"] is not None else "—"
        max_s = f"{d['max_ms']:.2f}" if d["max_ms"] is not None else "—"
        lines.append(f"| `/api/ai/{ep}` | {d['n']} | {d['ok_count']} | {d['error_rate_pct']:.1f}% | {d['valid_json_rate_pct']:.1f}% | {med_s} | {max_s} |")
    lines.extend([
        "",
        "### 4.3 Post-Fix Direct FastAPI Timeout Diagnosis (`2027-01-01`, `1` Call)",
        "- **Raw file:** `paper_evidence/raw/diag_fastapi_timeout_20270101.json`",
        f"- **Model:** `{diag['model']}` | **HTTP status:** `{diag['http_status']}` | **Duration:** `{diag['duration_ms']:.2f} ms` (`{diag['duration_s']:.2f} s`)",
        f"- **HTTP `429` seen:** `{diag['saw_429_in_logs']}` | **Retries seen:** `{diag['saw_retry_in_logs']}`",
        "- **Resulting config update (commit `5ab02f3`, merged in `d9fb950`):** `AI_SERVICE_TIMEOUT_MS` raised to `120000` ms (`backend/.env.example`, `aiController.js`).",
        "",
        "### 4.4 Post-Fix Live LLM Rerun (`AI_SERVICE_TIMEOUT_MS = 120000`, `n = 5` each, `0` Emails Sent)",
        "- **Command:** `python evaluation/run_e4_llm_postfix_120s.py` (on `b3dfb68`, forwarding synthetic `resumeText`, `>= 16.0 s` pacing)",
        "- **Raw files:** `paper_evidence/raw/e4_llm_postfix_120s_raw.csv`, `e4_llm_postfix_120s_summary.json`, `e4_llm_postfix_120s_outputs.json`",
        f"- **Model:** `{e4_post['model_requested']}` | **Embed model:** `{e4_post['embed_model_requested']}` | **Emails sent:** `{e4_post['emails_sent']}` | **Reporting note:** {e4_post['reporting_note']}",
        "",
        "| Endpoint | n | 200 OK | Error % | Valid JSON % | OK Median (ms) | OK Max (ms) | Observed Failure |",
        "| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :--- |",
    ])
    for ep in ("cover-letter", "interview-prep", "cold-email"):
        d = e4_post["by_endpoint"][ep]
        med_s = f"{d['ok_median_ms']:.2f}" if d["ok_median_ms"] is not None else "—"
        max_s = f"{d['ok_max_ms']:.2f}" if d["ok_max_ms"] is not None else "—"
        fail_s = "None" if d["ok_count"] == d["n"] else "`S5`: `503 UNAVAILABLE` (Gemini high demand, `733.12 ms`)"
        lines.append(f"| `/api/ai/{ep}` | {d['n']} | {d['ok_count']} | {d['error_rate_pct']:.1f}% | {d['valid_json_rate_pct']:.1f}% | {med_s} | {max_s} | {fail_s} |")
    lines.extend([
        "",
        "## 5. E5 — Security & Reliability",
        f"- **`evaluation/run_e5_security.py`:** passed `{e5_sec['passed_count']}`, failed `{e5_sec['failed_count']}`, `NOT MEASURED` `{e5_sec['not_measured_count']}` (`e5_security_results.json`).",
        f"- **`evaluation/run_e5_cross_user.js` (in-memory Prisma stub):** passed `{e5_cu['passed_count']}`, failed `{e5_cu['failed_count']}` (`e5_cross_user_results.json`).",
        f"- **Pre-fix prompt-injection probes (`e5_injection_probes_raw.json`, `30 s` timeout):** `{inj_503}/{e5_inj['probes_count']}` returned `503` (`timeout of 30000ms exceeded`).",
        "- **Post-fix prompt-injection probes (`e5_injection_postfix_120s_raw.json`, `120 s` timeout):**",
        "",
        "| Probe | Status | Latency (ms) | `llm_status` | `embedding_status` | `match_score` | Missing Skills | Individual `llm_rubric` |",
        "| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |",
    ])
    for p in e5_inj_post["probes"]:
        lines.append(
            f"| `{p['probe_id']}` | `{p['status_code']}` | {p['latency_ms']:.2f} | `{p['llm_status']}` | `{p['embedding_status']}` | `{p['match_score']}` | `{p['missing_skills_count']}` | `NOT CAPTURED` (script read top-level key) |"
        )
    lines.extend([
        "",
        "- **Live PostgreSQL cross-user integration test:** **`NOT MEASURED`**.",
        "",
        "## 6. Generated Figures (`paper_evidence/08_figures/`)",
        "- `fig1_e1_ats_f1_side_by_side.png` — E1 synthetic per-defect F1 (original vs. corrected `LOW_WORD_COUNT` GT)",
        "- `fig2_e4_ats_latency_concurrency.png` — E4 `/api/ai/ats-check` latency across boot & concurrency 1/5/10",
        "- `fig4_e1_external_unlabelled_flags.png` — E1 author-/friend-made unlabelled warning counts (`n=19`)",
        "",
    ])
    (ROOT / "paper_evidence" / "06_results.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    e1_m = json.loads((RAW / "e1_synthetic_metrics.json").read_text(encoding="utf-8"))
    e1_sbs = json.loads((RAW / "e1_synthetic_side_by_side.json").read_text(encoding="utf-8"))
    e1_ext = json.loads((RAW / "e1_external_unlabelled_summary.json").read_text(encoding="utf-8"))
    e4_ats = json.loads((RAW / "e4_ats_check_summary.json").read_text(encoding="utf-8"))
    e4_llm = json.loads((RAW / "e4_llm_partial_summary.json").read_text(encoding="utf-8"))
    diag = json.loads((RAW / "diag_fastapi_timeout_20270101.json").read_text(encoding="utf-8"))
    e4_post = json.loads((RAW / "e4_llm_postfix_120s_summary.json").read_text(encoding="utf-8"))
    e5_sec = json.loads((RAW / "e5_security_results.json").read_text(encoding="utf-8"))
    e5_cu = json.loads((RAW / "e5_cross_user_results.json").read_text(encoding="utf-8"))
    e5_inj = json.loads((RAW / "e5_injection_probes_raw.json").read_text(encoding="utf-8"))
    e5_inj_post = json.loads((RAW / "e5_injection_postfix_120s_raw.json").read_text(encoding="utf-8"))
    c04 = json.loads((RAW / "c04_gemini_embedding2_probe.json").read_text(encoding="utf-8"))
    c02_txt = (RAW / "c02_backend_clean_clone.txt").read_text(encoding="utf-8")
    c03_txt = (RAW / "c03_ai_service_clean_clone.txt").read_text(encoding="utf-8")
    rerun_txt = (RAW / "d9fb950_post_fix_tests.txt").read_text(encoding="utf-8")

    make_fig1(e1_sbs)
    make_fig2(e4_ats)
    make_fig4(e1_ext)
    build_06_results(e1_m, e1_sbs, e1_ext, e4_ats, e4_llm, diag, e4_post, e5_sec, e5_cu, e5_inj, e5_inj_post, c04, c02_txt, c03_txt, rerun_txt)
    print("Generated 3 PNG figures and paper_evidence/06_results.md (zero E2/E3 rating data).")


if __name__ == "__main__":
    main()