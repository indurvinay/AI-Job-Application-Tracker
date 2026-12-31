"""
Compute E2 offline statistics ONLY from verified files currently on disk:
  - Inter-rater agreement (pairwise Spearman rho + ordinal Krippendorff's alpha)
  - Real offline scoring (keyword_overlap, tfidf_cosine, 2-way baseline average)
  - Spearman rho vs. median human rating with 95% bootstrap CI (B=5000, seed=20261230)
  - Paired bootstrap 95% CI for delta_rho = rho(tfidf) - rho(keyword)

Does NOT run Gemini API calls. Marks embedding_cosine, llm_rubric, full hybrid,
and repeat-run variance honestly as NOT MEASURED.
"""

from __future__ import annotations

import csv
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ai-service"))
sys.path.insert(0, str(ROOT / "evaluation"))

from scoring import compute_keyword_overlap, compute_tfidf_cosine  # noqa: E402
from validate_sheets import read_xlsx_sheets  # noqa: E402

RAW_DIR = ROOT / "paper_evidence" / "raw"
SHEETS_DIR = ROOT / "paper_evidence" / "sheets"
SEED = 20261230
BOOT_B = 5000


def _ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(x: list[float], y: list[float]) -> float:
    rx = _ranks(x)
    ry = _ranks(y)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def krippendorff_alpha_ordinal(matrix: list[list[int]]) -> float:
    """
    matrix: list of items, each containing list of ratings from all raters (complete data).
    Uses exact ordinal distance metric d^2(c, k) = (sum_{g=c..k} n_g - (n_c + n_k)/2)^2.
    """
    all_vals = [v for row in matrix for v in row]
    cats = sorted(set(all_vals))
    if len(cats) <= 1:
        return 1.0
    n_c = {c: sum(1 for v in all_vals if v == c) for c in cats}
    total_n = sum(n_c.values())

    def d2(c: int, k: int) -> float:
        if c == k:
            return 0.0
        lo, hi = (c, k) if c < k else (k, c)
        mid_sum = sum(n_c[g] for g in cats if lo <= g <= hi)
        val = mid_sum - (n_c[lo] + n_c[hi]) / 2.0
        return val * val

    # Observed disagreement Do (Hayes & Krippendorff 2007, exact complete/general form)
    do_sum = 0.0
    for row in matrix:
        m = len(row)
        if m < 2:
            continue
        pair_sum = 0.0
        for i in range(m):
            for j in range(m):
                if i != j:
                    pair_sum += d2(row[i], row[j])
        do_sum += pair_sum / (m - 1)
    d_o = do_sum / total_n if total_n else 0.0

    # Expected disagreement De
    de_num = 0.0
    for c in cats:
        for k in cats:
            de_num += n_c[c] * n_c[k] * d2(c, k)
    d_e = de_num / (total_n * (total_n - 1)) if total_n > 1 else 0.0
    if d_e == 0.0:
        return 1.0
    return 1.0 - (d_o / d_e)


def load_rater(fn: str) -> dict[str, int]:
    sh = read_xlsx_sheets(SHEETS_DIR / fn)["Sheet"]
    out = {}
    for r in sh[1:]:
        pid = (r.get("A") or "").strip()
        if pid and pid.upper() != "EXAMPLE":
            out[pid] = int(float((r.get("E") or "").strip()))
    return out


def pct(sorted_vals: list[float], p: float) -> float:
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    return sorted_vals[f] if f == c else sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def bootstrap_spearman(scores: list[float], target: list[float], seed: int) -> dict:
    rng = random.Random(seed)
    n = len(scores)
    point = spearman_rho(scores, target)
    boots = []
    for _ in range(BOOT_B):
        idxs = [rng.randrange(n) for _ in range(n)]
        boots.append(spearman_rho([scores[i] for i in idxs], [target[i] for i in idxs]))
    boots.sort()
    return {
        "spearman_rho": round(point, 4),
        "ci_95_low": round(pct(boots, 2.5), 4),
        "ci_95_high": round(pct(boots, 97.5), 4),
        "n": n,
    }


def paired_bootstrap_delta(a: list[float], b: list[float], target: list[float], seed: int) -> dict:
    rng = random.Random(seed)
    n = len(target)
    point = spearman_rho(a, target) - spearman_rho(b, target)
    deltas = []
    for _ in range(BOOT_B):
        idxs = [rng.randrange(n) for _ in range(n)]
        ta = [target[i] for i in idxs]
        deltas.append(spearman_rho([a[i] for i in idxs], ta) - spearman_rho([b[i] for i in idxs], ta))
    deltas.sort()
    return {
        "delta_rho": round(point, 4),
        "ci_95_low": round(pct(deltas, 2.5), 4),
        "ci_95_high": round(pct(deltas, 97.5), 4),
    }


def main():
    pairs = json.loads((ROOT / "evaluation" / "e2_pairs.json").read_text(encoding="utf-8"))
    r1 = load_rater("rater_1.xlsx")
    r2 = load_rater("rater_2.xlsx")
    r3 = load_rater("rater_3.xlsx")

    rows = []
    med_human = []
    kw_scores = []
    tf_scores = []
    matrix = []

    for p in pairs:
        pid = p["pair_id"]
        ratings = sorted([r1[pid], r2[pid], r3[pid]])
        med = float(ratings[1])
        kw, _, _ = compute_keyword_overlap(p["resume_text"], p["job_description"])
        tf = compute_tfidf_cosine(p["resume_text"], p["job_description"])
        med_human.append(med)
        kw_scores.append(kw)
        tf_scores.append(tf)
        matrix.append([r1[pid], r2[pid], r3[pid]])
        rows.append({
            "pair_id": pid,
            "domain": p["domain"],
            "r1": r1[pid],
            "r2": r2[pid],
            "r3": r3[pid],
            "median_human": med,
            "keyword_overlap": kw,
            "tfidf_cosine": tf,
            "embedding_cosine": "NOT_MEASURED",
            "llm_rubric": "NOT_MEASURED",
            "hybrid_full": "NOT_MEASURED",
        })

    r1_list = [r1[p["pair_id"]] for p in pairs]
    r2_list = [r2[p["pair_id"]] for p in pairs]
    r3_list = [r3[p["pair_id"]] for p in pairs]

    report = {
        "experiment": "E2_offline_partial",
        "complete_cases_n": len(pairs),
        "dropped_pairs": 0,
        "reviewer_caveat": "reviewer.xlsx (renamed from reviewer (1).xlsx) marked No on 36/36 synthetic pairs; R1/R3 metadata blank; R2 is first author (independence threat).",
        "bootstrap_B": BOOT_B,
        "seed": SEED,
        "inter_rater_agreement": {
            "exact_3way_agreement": f"{sum(1 for row in matrix if len(set(row)) == 1)}/{len(matrix)}",
            "krippendorff_alpha_ordinal": round(krippendorff_alpha_ordinal(matrix), 4),
            "spearman_r1_r2": round(spearman_rho(r1_list, r2_list), 4),
            "spearman_r1_r3": round(spearman_rho(r1_list, r3_list), 4),
            "spearman_r2_r3": round(spearman_rho(r2_list, r3_list), 4),
        },
        "method_correlations_vs_median_human": {
            "keyword_overlap": bootstrap_spearman(kw_scores, med_human, SEED),
            "tfidf_cosine": bootstrap_spearman(tf_scores, med_human, SEED + 1),
            "embedding_cosine": "NOT MEASURED — live Gemini run awaiting reviewer/override approval",
            "llm_rubric": "NOT MEASURED — live Gemini run awaiting reviewer/override approval",
            "hybrid_full": "NOT MEASURED — requires embedding_cosine and llm_rubric",
        },
        "paired_delta_rho": {
            "tfidf_minus_keyword": paired_bootstrap_delta(tf_scores, kw_scores, med_human, SEED + 2),
        },
        "llm_repeat_variance": "NOT MEASURED — live Gemini run not executed",
    }

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with (RAW_DIR / "e2_offline_scores.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (RAW_DIR / "e2_offline_stats.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
