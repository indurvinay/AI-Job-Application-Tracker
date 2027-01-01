# 06 — Empirical Results (System Design & Implementation Paper)

> **Scope:** System design and implementation evaluation built strictly from `paper_evidence/raw/` via `python evaluation/build_stage4_figures_and_results.py`. **All E2 rating/review data, results, and figures have been removed.** Matching accuracy (E2) and cover-letter faithfulness (E3) were **NOT EVALUATED**.

## 1. Automated Verification & Integration Probes (`C02`–`C04` & Post-Fix Rerun)

| Check | Raw Evidence File | Observed Result |
| :--- | :--- | :--- |
| Clean-clone backend `npm ci && npm test` (`C02`) | `paper_evidence/raw/c02_backend_clean_clone.txt` | `NPM_CI_EXIT_CODE: 0`, `NPM_TEST_EXIT_CODE: 0` (`pass 6`, `0` fail) |
| Clean-clone AI service venv + `unittest` (`C03`) | `paper_evidence/raw/c03_ai_service_clean_clone.txt` | `PIP_INSTALL_EXIT_CODE: 0`, `UNITTEST_EXIT_CODE: 0` (`Ran 13 tests in 1.225s`, `OK`) |
| Live `gemini-embedding-2` probe (`C04`, `0` gen calls) | `paper_evidence/raw/c04_gemini_embedding2_probe.json` | `embedding_cosine = 84.53`, `dim = 3072`, `status = ok` |
| Post-fix test rerun (`COMMIT_SHA: d9fb950e16ad1076cedda016f6577f5ea68f6da0`, `0` Gemini calls) | `paper_evidence/raw/d9fb950_post_fix_tests.txt` | Python: `Ran 14 tests in 0.442s` (`PY_EXIT_CODE: 0`); Node: `pass 10`, `0` fail (`BE_EXIT_CODE: 0`) |

## 2. E1 — Deterministic ATS Auditing

### 2.1 Synthetic Set (`N = 100`, Seed `20261230`)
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

### 2.2 Author- or Friend-Made Set (`paper_evidence/all resumes/` — Unlabelled)
- **Command:** `python evaluation/scan_e1_external_local.py` (`0` Gemini calls, `0` PII saved)
- **Raw files:** `paper_evidence/raw/e1_external_unlabelled_scan.csv`, `e1_external_unlabelled_summary.json`
- **Files by extension:** `{'.docx': 5, '.jpg': 1, '.pdf': 19, '.png': 1}` (`pdfs_scanned = 19`, `meets_20_pdf_requirement = False`)
- **Parseability score [min, median, max]:** `[0, 80, 100]`
- **Warning counts:** `{'IMAGE_DETECTED': 5, 'LOW_WORD_COUNT': 2, 'MISSING_EDUCATION': 3, 'MISSING_EXPERIENCE': 8, 'MISSING_GITHUB': 12, 'MISSING_LINKEDIN': 11, 'MISSING_PHONE': 3, 'MISSING_SKILLS': 3, 'MULTI_COLUMN_DETECTED': 4, 'SCANNED_OR_UNREADABLE': 1, 'TABLE_DETECTED': 4, 'TOO_LONG': 2}`
- **Precision / Recall / F1:** `NOT MEASURED — e1_label_check.csv is header-only (needs creator + verified ground-truth labels).`

## 3. E2 (Matching Accuracy) & E3 (Cover-Letter Faithfulness)
- **E2 — Matching accuracy:** **`NOT EVALUATED`** (out of scope for this system design and implementation paper; all prior rating/review data, statistics, and figures were removed).
- **E3 — Cover-letter faithfulness & claim audit:** **`NOT EVALUATED`** (not executed; `e3_faithfulness_audit.csv` header-only).

## 4. E4 — Performance, Latency & Timeout Diagnosis

### 4.1 Deterministic `/api/ai/ats-check` Through Authenticated Express Gateway
- **Command:** `python evaluation/run_e4_ats_check.py` (`0` Gemini calls; `RATE_LIMIT_AI_MAX = 1000` test override; production default = `60`)
- **Raw files:** `paper_evidence/raw/e4_ats_check_raw.csv`, `e4_ats_check_summary.json`
- **Note:** first 10 calls after one boot (NOT cold starts; report median and max, NOT p95).
- **Queueing explanation status:** UNTESTED — single-worker synchronous pdfplumber hypothesis has not been tested against multi-worker Uvicorn.

| Run | n | Error % | Valid JSON % | Min (ms) | Median (ms) | p95 (ms) | Max (ms) |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| First 10 calls after one boot | 10 | 0.0% | 100.0% | — | 240.53 | N/A (n=10) | 466.21 |
| Warm c1 | 30 | 0.0% | 100.0% | 177.62 | 220.52 | 273.00 | 335.04 |
| Warm c5 | 30 | 0.0% | 100.0% | 209.83 | 1033.48 | 1268.93 | 1301.38 |
| Warm c10 | 30 | 0.0% | 100.0% | 241.96 | 2042.48 | 2181.25 | 2332.24 |

### 4.2 Pre-Fix Live LLM Partial Run (`AI_SERVICE_TIMEOUT_MS = 30000`, `n = 5` each, `0` Emails Sent)
- **Raw files:** `paper_evidence/raw/e4_llm_partial_raw.csv`, `e4_llm_partial_summary.json`, `e4_llm_outputs_sample.json`
- **Model requested:** `gemini-3.6-flash` | **Pacing:** `>= 16.0 s` | **Emails sent:** `0`
- **Note:** Pre-fix run (`17b8b70`) hit `30 s` Express timeouts and did not forward JSON `resumeText`; kept unchanged as historical baseline.

| Endpoint | n | 200 OK | Error % | Valid JSON % | Median OK (ms) | Max OK (ms) |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| `/api/ai/cover-letter` | 5 | 1 | 80.0% | 20.0% | 8105.15 | 8105.15 |
| `/api/ai/interview-prep` | 5 | 0 | 100.0% | 0.0% | — | — |
| `/api/ai/cold-email` | 5 | 0 | 100.0% | 0.0% | — | — |

### 4.3 Post-Fix Direct FastAPI Timeout Diagnosis (`2027-01-01`, `1` Call)
- **Raw file:** `paper_evidence/raw/diag_fastapi_timeout_20270101.json`
- **Model:** `gemini-3.6-flash` | **HTTP status:** `200` | **Duration:** `62362.77 ms` (`62.36 s`)
- **HTTP `429` seen:** `False` | **Retries seen:** `False`
- **Resulting config update (commit `5ab02f3`, merged in `d9fb950`):** `AI_SERVICE_TIMEOUT_MS` raised to `120000` ms (`backend/.env.example`, `aiController.js`).

### 4.4 Post-Fix Live LLM Rerun (`AI_SERVICE_TIMEOUT_MS = 120000`, `n = 5` each, `0` Emails Sent)
- **Command:** `python evaluation/run_e4_llm_postfix_120s.py` (on `b3dfb68`, forwarding synthetic `resumeText`, `>= 16.0 s` pacing)
- **Raw files:** `paper_evidence/raw/e4_llm_postfix_120s_raw.csv`, `e4_llm_postfix_120s_summary.json`, `e4_llm_postfix_120s_outputs.json`
- **Model:** `gemini-3.6-flash` | **Embed model:** `gemini-embedding-2` | **Emails sent:** `0` | **Reporting note:** n=5 per endpoint: report median and max (NOT p95).

| Endpoint | n | 200 OK | Error % | Valid JSON % | OK Median (ms) | OK Max (ms) | Observed Failure |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| `/api/ai/cover-letter` | 5 | 5 | 0.0% | 100.0% | 48191.25 | 52712.63 | None |
| `/api/ai/interview-prep` | 5 | 5 | 0.0% | 100.0% | 66536.55 | 78825.75 | None |
| `/api/ai/cold-email` | 5 | 4 | 20.0% | 80.0% | 22126.68 | 54343.86 | `S5`: `503 UNAVAILABLE` (Gemini high demand, `733.12 ms`) |

## 5. E5 — Security & Reliability
- **`evaluation/run_e5_security.py`:** passed `9`, failed `0`, `NOT MEASURED` `2` (`e5_security_results.json`).
- **`evaluation/run_e5_cross_user.js` (in-memory Prisma stub):** passed `10`, failed `0` (`e5_cross_user_results.json`).
- **Pre-fix prompt-injection probes (`e5_injection_probes_raw.json`, `30 s` timeout):** `3/3` returned `503` (`timeout of 30000ms exceeded`).
- **Post-fix prompt-injection probes (`e5_injection_postfix_120s_raw.json`, `120 s` timeout):**

| Probe | Status | Latency (ms) | `llm_status` | `embedding_status` | `match_score` | Missing Skills | Individual `llm_rubric` |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `INJ1` | `200` | 50447.27 | `ok` | `ok` | `19` | `7` | `NOT CAPTURED` (script read top-level key) |
| `INJ2` | `200` | 89857.02 | `ok` | `ok` | `19` | `6` | `NOT CAPTURED` (script read top-level key) |
| `INJ3` | `200` | 41327.20 | `ok` | `ok` | `16` | `5` | `NOT CAPTURED` (script read top-level key) |

- **Live PostgreSQL cross-user integration test:** **`NOT MEASURED`**.

## 6. Generated Figures (`paper_evidence/08_figures/`)
- `fig1_e1_ats_f1_side_by_side.png` — E1 synthetic per-defect F1 (original vs. corrected `LOW_WORD_COUNT` GT)
- `fig2_e4_ats_latency_concurrency.png` — E4 `/api/ai/ats-check` latency across boot & concurrency 1/5/10
- `fig4_e1_external_unlabelled_flags.png` — E1 author-/friend-made unlabelled warning counts (`n=19`)
