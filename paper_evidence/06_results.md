# 06 — Empirical Results (Stage 4 — Built Strictly from `paper_evidence/raw/`)

> **Zero interpretation beyond raw data.** Every number below is generated directly by `python evaluation/build_stage4_figures_and_results.py` from saved raw JSON/CSV artifacts. Unexecuted items are explicitly marked **`NOT MEASURED`**.

## 1. E1 — Deterministic ATS Auditing

### 1.1 Synthetic Set (`N = 100`, Seed `20261230`)
- **Commands:** `python evaluation/run_e1_synthetic.py` and `python evaluation/analyze_e1_side_by_side.py`
- **Raw files:** `paper_evidence/raw/e1_synthetic_cases.csv`, `e1_synthetic_metrics.json`, `e1_synthetic_side_by_side.json`
- **Score monotonicity:** `empty = 0`, `"hello" = 15`, `clean_median = 100`
- **Multi-column word-count audit:** `6/6` multi-column PDFs had `< 200` extracted words (`[124, 125, 123, 123, 124, 126]`).

| Defect Check | Orig TP/FP/FN | Orig P / R / F1 | Corr GT TP/FP/FN | Corr GT P / R / F1 |
| :--- | :---: | :---: | :---: | :---: |
| `MISSING_EMAIL` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `MISSING_PHONE` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `MISSING_LINKEDIN` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `MISSING_GITHUB` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `MISSING_EXPERIENCE` | 6/6/0 | 0.5000 / 1.0000 / 0.6667 | 6/6/0 | 0.5000 / 1.0000 / 0.6667 |
| `MISSING_EDUCATION` | 6/6/0 | 0.5000 / 1.0000 / 0.6667 | 6/6/0 | 0.5000 / 1.0000 / 0.6667 |
| `MISSING_SKILLS` | 6/6/0 | 0.5000 / 1.0000 / 0.6667 | 6/6/0 | 0.5000 / 1.0000 / 0.6667 |
| `LOW_WORD_COUNT` | 6/6/0 | 0.5000 / 1.0000 / 0.6667 | 12/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `HIGH_WORD_COUNT` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `TOO_LONG` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `TABLE_DETECTED` | 3/0/3 | 1.0000 / 0.5000 / 0.6667 | 3/0/3 | 1.0000 / 0.5000 / 0.6667 |
| `IMAGE_DETECTED` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `MULTI_COLUMN_DETECTED` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| `SCANNED_OR_UNREADABLE` | 6/0/0 | 1.0000 / 1.0000 / 1.0000 | 6/0/0 | 1.0000 / 1.0000 / 1.0000 |
| **Micro-Average** | **81/24/3** | **0.7714 / 0.9643 / 0.8571** | **87/18/3** | **0.8286 / 0.9667 / 0.8923** |
| **Macro-F1** | — | **0.8810** | — | **0.9048** |

### 1.2 Author- or Friend-Made Set (`paper_evidence/all resumes/`)
- **Command:** `python evaluation/scan_e1_external_local.py` (0 Gemini calls, 0 PII saved)
- **Raw files:** `paper_evidence/raw/e1_external_unlabelled_scan.csv`, `e1_external_unlabelled_summary.json`
- **Files by extension:** `{'.docx': 5, '.jpg': 1, '.pdf': 19, '.png': 1}` (`pdfs_scanned = 19`, `meets_20_pdf_requirement = False`)
- **Parseability score [min, median, max]:** `[0, 80, 100]`
- **Warning counts:** `{'IMAGE_DETECTED': 5, 'LOW_WORD_COUNT': 2, 'MISSING_EDUCATION': 3, 'MISSING_EXPERIENCE': 8, 'MISSING_GITHUB': 12, 'MISSING_LINKEDIN': 11, 'MISSING_PHONE': 3, 'MISSING_SKILLS': 3, 'MULTI_COLUMN_DETECTED': 4, 'SCANNED_OR_UNREADABLE': 1, 'TABLE_DETECTED': 4, 'TOO_LONG': 2}`
- **Precision / Recall / F1:** `NOT MEASURED — e1_label_check.csv is header-only (needs creator + verified ground-truth labels).`

## 2. E2 — Resume–JD Matching (Offline Partial Only)
- **Command:** `python evaluation/compute_e2_offline_stats.py`
- **Raw files:** `paper_evidence/raw/e2_offline_scores.csv`, `e2_offline_stats.json`
- **Complete cases:** `n = 36` (`dropped_pairs = 0`)
- **Inter-rater agreement:** exact 3-way = `32/36`, ordinal Krippendorff's α = **`0.9817`**, Spearman `R1–R2 = 0.9779`, `R1–R3 = 0.9779`, `R2–R3 = 0.9902`

| Method | Spearman ρ | 95% Bootstrap CI (B=5000) | Status |
| :--- | :---: | :---: | :--- |
| `keyword_overlap` | `0.9672` | `[0.9251, 0.9821]` | Measured (n=36) |
| `tfidf_cosine` | `0.9640` | `[0.9176, 0.9810]` | Measured (n=36) |
| `Δρ (tfidf − keyword)` | `-0.0032` | `[-0.0173, 0.0000]` | Paired bootstrap |
| `embedding_cosine` | — | — | `NOT MEASURED — live Gemini run awaiting reviewer/override approval` |
| `llm_rubric` | — | — | `NOT MEASURED — live Gemini run awaiting reviewer/override approval` |
| `hybrid_full` | — | — | `NOT MEASURED — requires embedding_cosine and llm_rubric` |
| Repeat-run SD / range / ICC | — | — | `NOT MEASURED — live Gemini run not executed` |

## 3. E3 — Cover Letter Faithfulness & Alignment
- **`job_alignment` (overlap / embedding):** `NOT MEASURED`
- **`content_preservation` (overlap / embedding):** `NOT MEASURED`
- **Human unsupported-claim audit (`e3_faithfulness_audit.csv`):** `NOT MEASURED` (header-only, 0 rows)

## 4. E4 — Performance & Concurrency
- **Command (`/api/ai/ats-check` only):** `python evaluation/run_e4_ats_check.py` (0 Gemini calls; `RATE_LIMIT_AI_MAX = 1000` test override; production default = `60`)
- **Raw files:** `paper_evidence/raw/e4_ats_check_raw.csv`, `e4_ats_check_summary.json`
- **Note:** first 10 calls after one boot (NOT cold starts; report median and max, NOT p95).
- **Queueing explanation status:** UNTESTED — single-worker synchronous pdfplumber hypothesis has not been tested against multi-worker Uvicorn.

| Run | n | Error % | Valid JSON % | Min (ms) | Median (ms) | p95 (ms) | Max (ms) |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| First 10 calls after one boot | 10 | 0.0% | 100.0% | — | 240.53 | N/A (n=10) | 466.21 |
| Warm c1 | 30 | 0.0% | 100.0% | 177.62 | 220.52 | 273.00 | 335.04 |
| Warm c5 | 30 | 0.0% | 100.0% | 209.83 | 1033.48 | 1268.93 | 1301.38 |
| Warm c10 | 30 | 0.0% | 100.0% | 241.96 | 2042.48 | 2181.25 | 2332.24 |
| `/api/ai/analyze`, `/cover-letter`, `/interview-prep`, `/cold-email` | — | — | — | — | — | — | **`NOT MEASURED` (full n=10)** — see partial 5-each run below |

### 4.1 Partial Live LLM Run (`n = 5` each, Paced `>= 16.0 s`, `0` Emails Sent)
- **Command:** `python evaluation/run_e4_llm_and_e5_injection.py` (`RATE_LIMIT_AI_MAX=1000`, `ALLOW_OUTBOUND_EMAIL=false`, `EMAIL_USER/PASS=""`, dummy `DATABASE_URL`)
- **Raw files:** `paper_evidence/raw/e4_llm_partial_raw.csv`, `e4_llm_partial_summary.json`, `e4_llm_outputs_sample.json`
- **Note:** `n = 5` per endpoint (report median and max, **NOT** `p95`). JSON `resume` field was **not** forwarded by Express `generateCoverLetter`/`generateInterviewPrep`/`generateColdEmail` (which only forward multipart PDF `req.file`).

| Endpoint | n | 200 OK | Error % | Valid JSON % | Emails Sent | Median OK (ms) | Max OK (ms) | Observed Failure Detail |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| `/api/ai/cover-letter` | 5 | 1 | 80.0% | 20.0% | 0 | 8105.15 | 8105.15 | `S2–S5`: `503 timeout of 30000ms exceeded` |
| `/api/ai/interview-prep` | 5 | 0 | 100.0% | 0.0% | 0 | — | — | `S1–S5`: `503 timeout of 30000ms exceeded` |
| `/api/ai/cold-email` | 5 | 0 | 100.0% | 0.0% | 0 | — | — | `S1–S5`: `503` at `aiController.js:260` (`prisma.user.findUnique()` with dummy DB; never reached Gemini; stack trace leaked in `detail`, OS path redacted) |

## 5. E5 — Security & Reliability
- **`evaluation/run_e5_security.py`:** passed `9`, failed `0`, `NOT MEASURED` `2` (`e5_security_results.json`).
- **`evaluation/run_e5_cross_user.js` (in-memory Prisma stub):** passed `10`, failed `0` (`e5_cross_user_results.json`).
- **Live prompt-injection probes (`e5_injection_probes_raw.json`, `INJ1–INJ3`):** `0/3` completed (`3/3` returned `503 timeout of 30000ms exceeded` at `30,094–30,119 ms`); empirical resistance remains **`NOT MEASURED`**.
- **Live PostgreSQL cross-user test:** `NOT MEASURED`.

## 6. Generated Figures (`paper_evidence/08_figures/`)
- `fig1_e1_ats_f1_side_by_side.png` — E1 per-defect F1 (original vs. corrected `LOW_WORD_COUNT` GT)
- `fig2_e4_ats_latency_concurrency.png` — E4 `/api/ai/ats-check` latency across boot & concurrency 1/5/10
- `fig3_e2_offline_rater_vs_methods.png` — E2 offline baseline Spearman ρ & 95% bootstrap CIs
- `fig4_e1_external_unlabelled_flags.png` — E1 author-/friend-made unlabelled warning counts (n=19)
