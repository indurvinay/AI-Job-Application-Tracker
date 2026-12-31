"""
Stage 4 generator: reads ONLY from paper_evidence/raw/*.json & *.csv (never modifies them).
Generates:
  - paper_evidence/08_figures/fig1_e1_ats_f1_side_by_side.png
  - paper_evidence/08_figures/fig2_e4_ats_latency_concurrency.png
  - paper_evidence/08_figures/fig3_e2_offline_rater_vs_methods.png
  - paper_evidence/08_figures/fig4_e1_external_unlabelled_flags.png
  - paper_evidence/06_results.md
"""

from __future__ import annotations

import json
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


def make_fig3(e2: dict):
    mc = e2["method_correlations_vs_median_human"]
    names = ["keyword_overlap\n(measured, n=36)", "tfidf_cosine\n(measured, n=36)"]
    pts = [mc["keyword_overlap"]["spearman_rho"], mc["tfidf_cosine"]["spearman_rho"]]
    lo_err = [pts[0] - mc["keyword_overlap"]["ci_95_low"], pts[1] - mc["tfidf_cosine"]["ci_95_low"]]
    hi_err = [mc["keyword_overlap"]["ci_95_high"] - pts[0], mc["tfidf_cosine"]["ci_95_high"] - pts[1]]

    fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=300)
    y = np.arange(len(names))
    ax.errorbar(pts, y, xerr=[lo_err, hi_err], fmt="o", color="#1d4ed8", ecolor="#64748b", elinewidth=2, capsize=5, markersize=8)
    for yi, p, le, he in zip(y, pts, lo_err, hi_err):
        ax.text(p, yi + 0.16, f"ρ={p:.4f} [{p-le:.4f}, {p+he:.4f}]", ha="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8.5)
    ax.set_xlim(0.85, 1.01)
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlabel("Spearman ρ vs. Median Human Rating (95% Bootstrap CI, B=5000)")
    ax.set_title("E2 Offline Baselines (Live Gemini Methods NOT MEASURED)")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(FIGS / "fig3_e2_offline_rater_vs_methods.png", dpi=300)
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


def build_06_results(e1_m, e1_sbs, e1_ext, e2, e4, e5_sec, e5_cu):
    lines = [
        "# 06 — Empirical Results (Stage 4 — Built Strictly from `paper_evidence/raw/`)",
        "",
        "> **Zero interpretation beyond raw data.** Every number below is generated directly by `python evaluation/build_stage4_figures_and_results.py` from saved raw JSON/CSV artifacts. Unexecuted items are explicitly marked **`NOT MEASURED`**.",
        "",
        "## 1. E1 — Deterministic ATS Auditing",
        "",
        "### 1.1 Synthetic Set (`N = 100`, Seed `20261230`)",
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
    om, cm = e1_sbs["original"]["micro"], e1_sbs["corrected_low_word_count_gt_only"]["micro"]
    lines.extend([
        f"| **Micro-Average** | **{om['tp']}/{om['fp']}/{om['fn']}** | **{om['precision']:.4f} / {om['recall']:.4f} / {om['f1']:.4f}** | **{cm['tp']}/{cm['fp']}/{cm['fn']}** | **{cm['precision']:.4f} / {cm['recall']:.4f} / {cm['f1']:.4f}** |",
        f"| **Macro-F1** | — | **{e1_sbs['original']['macro_f1']:.4f}** | — | **{e1_sbs['corrected_low_word_count_gt_only']['macro_f1']:.4f}** |",
        "",
        "### 1.2 Author- or Friend-Made Set (`paper_evidence/all resumes/`)",
        "- **Command:** `python evaluation/scan_e1_external_local.py` (0 Gemini calls, 0 PII saved)",
        "- **Raw files:** `paper_evidence/raw/e1_external_unlabelled_scan.csv`, `e1_external_unlabelled_summary.json`",
        f"- **Files by extension:** `{e1_ext['files_by_extension']}` (`pdfs_scanned = {e1_ext['pdfs_scanned']}`, `meets_20_pdf_requirement = {e1_ext['meets_20_pdf_requirement']}`)",
        f"- **Parseability score [min, median, max]:** `{e1_ext['scores_min_median_max']}`",
        f"- **Warning counts:** `{e1_ext['warning_flag_counts']}`",
        f"- **Precision / Recall / F1:** `{e1_ext['precision_recall_f1']}`",
        "",
        "## 2. E2 — Resume–JD Matching (Offline Partial Only)",
        "- **Command:** `python evaluation/compute_e2_offline_stats.py`",
        "- **Raw files:** `paper_evidence/raw/e2_offline_scores.csv`, `e2_offline_stats.json`",
        f"- **Complete cases:** `n = {e2['complete_cases_n']}` (`dropped_pairs = {e2['dropped_pairs']}`)",
        f"- **Inter-rater agreement:** exact 3-way = `{e2['inter_rater_agreement']['exact_3way_agreement']}`, ordinal Krippendorff's α = **`{e2['inter_rater_agreement']['krippendorff_alpha_ordinal']:.4f}`**, Spearman `R1–R2 = {e2['inter_rater_agreement']['spearman_r1_r2']:.4f}`, `R1–R3 = {e2['inter_rater_agreement']['spearman_r1_r3']:.4f}`, `R2–R3 = {e2['inter_rater_agreement']['spearman_r2_r3']:.4f}`",
        "",
        "| Method | Spearman ρ | 95% Bootstrap CI (B=5000) | Status |",
        "| :--- | :---: | :---: | :--- |",
    ])
    mc = e2["method_correlations_vs_median_human"]
    for mname in ("keyword_overlap", "tfidf_cosine"):
        d = mc[mname]
        lines.append(f"| `{mname}` | `{d['spearman_rho']:.4f}` | `[{d['ci_95_low']:.4f}, {d['ci_95_high']:.4f}]` | Measured (n={d['n']}) |")
    pd = e2["paired_delta_rho"]["tfidf_minus_keyword"]
    lines.extend([
        f"| `Δρ (tfidf − keyword)` | `{pd['delta_rho']:.4f}` | `[{pd['ci_95_low']:.4f}, {pd['ci_95_high']:.4f}]` | Paired bootstrap |",
        f"| `embedding_cosine` | — | — | `{mc['embedding_cosine']}` |",
        f"| `llm_rubric` | — | — | `{mc['llm_rubric']}` |",
        f"| `hybrid_full` | — | — | `{mc['hybrid_full']}` |",
        f"| Repeat-run SD / range / ICC | — | — | `{e2['llm_repeat_variance']}` |",
        "",
        "## 3. E3 — Cover Letter Faithfulness & Alignment",
        "- **`job_alignment` (overlap / embedding):** `NOT MEASURED`",
        "- **`content_preservation` (overlap / embedding):** `NOT MEASURED`",
        "- **Human unsupported-claim audit (`e3_faithfulness_audit.csv`):** `NOT MEASURED` (header-only, 0 rows)",
        "",
        "## 4. E4 — Performance & Concurrency",
        "- **Command (`/api/ai/ats-check` only):** `python evaluation/run_e4_ats_check.py` (0 Gemini calls; `RATE_LIMIT_AI_MAX = 1000` test override; production default = `60`)",
        "- **Raw files:** `paper_evidence/raw/e4_ats_check_raw.csv`, `e4_ats_check_summary.json`",
        f"- **Note:** {e4['initial_10_note']}",
        f"- **Queueing explanation status:** {e4['queueing_explanation_status']}",
        "",
        "| Run | n | Error % | Valid JSON % | Min (ms) | Median (ms) | p95 (ms) | Max (ms) |",
        "| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |",
        f"| First 10 calls after one boot | {e4['initial_10']['n']} | {e4['initial_10']['error_rate_pct']:.1f}% | {e4['initial_10']['valid_json_rate_pct']:.1f}% | — | {e4['initial_10']['median_ms']:.2f} | N/A (n=10) | {e4['initial_10']['max_ms']:.2f} |",
    ])
    for ck in ("c1", "c5", "c10"):
        d = e4["warm_30_by_concurrency"][ck]
        lines.append(
            f"| Warm {ck} | {d['n']} | {d['error_rate_pct']:.1f}% | {d['valid_json_rate_pct']:.1f}% | {d['min_ms']:.2f} | {d['median_ms']:.2f} | {d['p95_ms']:.2f} | {d['max_ms']:.2f} |"
        )
    lines.extend([
        "| `/api/ai/analyze`, `/cover-letter`, `/interview-prep`, `/cold-email` | — | — | — | — | — | — | **`NOT MEASURED`** |",
        "",
        "## 5. E5 — Security & Reliability",
        f"- **`evaluation/run_e5_security.py`:** passed `{e5_sec['passed_count']}`, failed `{e5_sec['failed_count']}`, `NOT MEASURED` `{e5_sec['not_measured_count']}` (`e5_security_results.json`).",
        f"- **`evaluation/run_e5_cross_user.js` (in-memory Prisma stub):** passed `{e5_cu['passed_count']}`, failed `{e5_cu['failed_count']}` (`e5_cross_user_results.json`).",
        "- **Live PostgreSQL cross-user test & live prompt-injection LLM probes:** `NOT MEASURED`.",
        "",
        "## 6. Generated Figures (`paper_evidence/08_figures/`)",
        "- `fig1_e1_ats_f1_side_by_side.png` — E1 per-defect F1 (original vs. corrected `LOW_WORD_COUNT` GT)",
        "- `fig2_e4_ats_latency_concurrency.png` — E4 `/api/ai/ats-check` latency across boot & concurrency 1/5/10",
        "- `fig3_e2_offline_rater_vs_methods.png` — E2 offline baseline Spearman ρ & 95% bootstrap CIs",
        "- `fig4_e1_external_unlabelled_flags.png` — E1 author-/friend-made unlabelled warning counts (n=19)",
        "",
    ])
    (ROOT / "paper_evidence" / "06_results.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    e1_m = json.loads((RAW / "e1_synthetic_metrics.json").read_text(encoding="utf-8"))
    e1_sbs = json.loads((RAW / "e1_synthetic_side_by_side.json").read_text(encoding="utf-8"))
    e1_ext = json.loads((RAW / "e1_external_unlabelled_summary.json").read_text(encoding="utf-8"))
    e2 = json.loads((RAW / "e2_offline_stats.json").read_text(encoding="utf-8"))
    e4 = json.loads((RAW / "e4_ats_check_summary.json").read_text(encoding="utf-8"))
    e5_sec = json.loads((RAW / "e5_security_results.json").read_text(encoding="utf-8"))
    e5_cu = json.loads((RAW / "e5_cross_user_results.json").read_text(encoding="utf-8"))

    make_fig1(e1_sbs)
    make_fig2(e4)
    make_fig3(e2)
    make_fig4(e1_ext)
    build_06_results(e1_m, e1_sbs, e1_ext, e2, e4, e5_sec, e5_cu)
    print("Generated 4 PNG figures and paper_evidence/06_results.md successfully.")


if __name__ == "__main__":
    main()
