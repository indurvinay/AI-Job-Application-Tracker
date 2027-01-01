# 11 — Self-Audit (System Design & Implementation Paper)

> **Auditor role:** Skeptical IEEE conference peer reviewer.  
> **Scope rule:** Rebuilt strictly from `paper_evidence/raw/` for a **system design and implementation paper**. All E2 rating/review data, results, and figures have been removed; **matching accuracy (E2) and cover-letter faithfulness (E3) were NOT EVALUATED**.

---

## 1. Raw-File Verification Table

| Artifact / Experiment | Metric / Check | Value Verified from Raw File | Raw File Source |
| :--- | :--- | :--- | :--- |
| **C02** (backend clean clone) | `npm ci` + `npm test` | `NPM_CI_EXIT_CODE: 0`, `NPM_TEST_EXIT_CODE: 0` (`pass 6`, `fail 0`) | `paper_evidence/raw/c02_backend_clean_clone.txt` |
| **C03** (AI service clean clone) | fresh venv + `unittest` | `PIP_INSTALL_EXIT_CODE: 0`, `UNITTEST_EXIT_CODE: 0` (`Ran 13 tests`, `OK`) | `paper_evidence/raw/c03_ai_service_clean_clone.txt` |
| **C04** (live embedding probe) | `gemini-embedding-2` | `embedding_cosine: 84.53`, `dim: 3072`, `status: ok`, `0` gen calls | `paper_evidence/raw/c04_gemini_embedding2_probe.json` |
| **Post-fix rerun** (`d9fb950`) | Python + Node test suites | Python `14/14 OK` (`PY_EXIT_CODE: 0`); Node `10/10 pass` (`BE_EXIT_CODE: 0`) | `paper_evidence/raw/d9fb950_post_fix_tests.txt` |
| **E1** (synthetic `N=100`) | Orig micro / macro-F1 | `81/24/3`, P=`0.7714`, R=`0.9643`, F1=`0.8571`, macro=`0.8810` | `e1_synthetic_cases.csv`, `e1_synthetic_side_by_side.json` |
| **E1** (synthetic `N=100`) | Corr `LOW_WORD_COUNT` GT | `87/18/3`, P=`0.8286`, R=`0.9667`, F1=`0.8923`, macro=`0.9048` | `e1_synthetic_cases.csv`, `e1_synthetic_side_by_side.json` |
| **E1** (synthetic `N=100`) | `TABLE_DETECTED` | `3/0/3`, R=`0.5000`, F1=`0.6667` (missed `3/3` horizontal-rule tables) | `e1_synthetic_side_by_side.json` |
| **E1** (ext unlabelled `n=19`) | Score range & warnings | `[0, 80, 100]`, `12` warning types, P/R/F1 `NOT MEASURED` | `e1_external_unlabelled_summary.json` |
| **E2** (matching accuracy) | All metrics & figures | **`NOT EVALUATED`** (rating/review data removed) | Removed |
| **E3** (cover-letter faithfulness) | All metrics & audit | **`NOT EVALUATED`** (`e3_faithfulness_audit.csv` header-only) | Header-only |
| **E4** (`/api/ai/ats-check`) | `initial_10` (`n=10`) | `err=0.0%`, `json=100.0%`, med=`240.53 ms`, max=`466.21 ms` | `e4_ats_check_raw.csv`, `e4_ats_check_summary.json` |
| **E4** (`/api/ai/ats-check`) | `warm c=1 / c=5 / c=10` | med `220.52 / 1033.48 / 2042.48 ms`; `p95` `273.00 / 1268.93 / 2181.25 ms` *(linear-interp `np.percentile`; nearest-rank noted: `277.50 / 1273.63 / 2182.66 ms`)* | `e4_ats_check_raw.csv`, `e4_ats_check_summary.json` |
| **E4** (pre-fix LLM `n=5` each) | `30 s` timeout batch | `cover-letter 1/5` (`8105.15 ms`), `interview-prep 0/5`, `cold-email 0/5` (DB lookup before FastAPI), `0` emails sent | `e4_llm_partial_raw.csv`, `e4_llm_partial_summary.json` |
| **Diagnosis** (`2027-01-01`) | Direct FastAPI `POST /cover-letter` | `200 OK`, **`62,362.77 ms` (`62.36 s`)**, `429=false`, `retry=false` | `diag_fastapi_timeout_20270101.json` |
| **E5** (security & stubbed cross-user) | Automated checks | `e5_security_results.json`: `9` pass / `0` fail / `2` `NOT MEASURED`; `e5_cross_user_results.json`: `10/10` pass (in-memory stub); pre-fix `INJ1–INJ3`: `3/3` `503` timeout | `e5_security_results.json`, `e5_cross_user_results.json`, `e5_injection_probes_raw.json` |
| **E4 post-fix** (`b3dfb68`, `120 s` timeout) | `n=5` each (`0` emails sent) | `cover-letter`: `5/5` (med `48.19 s`, max `52.71 s`); `interview-prep`: `5/5` (med `66.54 s`, max `78.83 s`); `cold-email`: `4/5` (OK med `22.13 s`, max `54.34 s`; `S5` upstream `503 UNAVAILABLE` in `733.12 ms`) | `e4_llm_postfix_120s_raw.csv`, `e4_llm_postfix_120s_summary.json` |
| **E5 post-fix** (`b3dfb68`, `120 s` timeout) | `INJ1–INJ3` probes | `3/3` `200 OK` (`50.45 / 89.86 / 41.33 s`), `llm_status=ok`, `embedding_status=ok`, `match_score=19/19/16`, missing skills `7/6/5`; individual `llm_rubric` not captured (top-level key bug in script) | `e5_injection_postfix_120s_raw.json` |

---

## 2. Removal Audit (Rating & Review Data)
- **Removed from Git (`git rm`):**
  - `paper_evidence/raw/e2_offline_scores.csv`, `paper_evidence/raw/e2_offline_stats.json`
  - `paper_evidence/08_figures/fig3_e2_offline_rater_vs_methods.png`
  - `paper_evidence/sheets/e2_rater_{1,2,3}.csv`
  - `paper_evidence/sheets/e2_v2_rater_{1,2,3}_blank.csv`, `paper_evidence/sheets/e2_v2_reviewer_blank.csv`
  - `evaluation/compute_e2_offline_stats.py`, `evaluation/validate_sheets.py`
- **Excluded via `.gitignore` (not deleted from local disk, never committed or pushed):** `paper_evidence/sheets/*.xlsx` and `paper_evidence/all resumes/`.
- **Docs rebuilt without any rating/review numbers:** `06_results.md`, `07_limitations.md`, `08_figures/SCREENSHOT_CHECKLIST.md`, `09_related_work.md`, `10_claims.csv`, `11_self_audit.md`.

---

## 3. Remaining Weaknesses for a System Design & Implementation Paper

| Severity | ID | Weakness | Mitigation / Required Author Action |
| :---: | :-: | :--- | :--- |
| **MAJOR** | W1 | **Matching accuracy (`E2`) and cover-letter faithfulness (`E3`) are `NOT EVALUATED`.** | Frame paper explicitly around **architecture, deterministic ATS auditing, fail-closed security, fault honesty, and latency behavior** — make **zero** accuracy or hallucination-rate claims. |
| **MAJOR** | W2 | **Post-fix rerun is `n=5` per endpoint (not full `n=10`), `cold-email S5` hit upstream Gemini `503 UNAVAILABLE`, and `INJ1–INJ3` JSON missed nested `methods.*.score` sub-scores.** | Report `median`/`max` only (`NOT p95`), disclose transient `503` honestly, and note sub-scores were not captured (`match_score=19/19/16` observed). |
| **MAJOR** | W3 | **External real-world ATS P/R/F1 `NOT MEASURED` (`19/20` local PDFs; `e1_label_check.csv` header-only).** | Label anonymized PDFs and add `1` more PDF if claiming real-world ATS F1. |
| **MAJOR** | W4 | **`TABLE_DETECTED` recall is `0.50` (`3/6`) and 2-column heading merge causes `18` persistent FPs.** | Disclose explicitly as rule-based extraction limitations and future work. |
| **MAJOR** | W5 | **All `13` references in `09_related_work.md` are `CANDIDATE — re-check`.** | Open each DOI/URL directly and verify before citing. |
| **MAJOR** | W6 | **E4 queueing hypothesis `UNTESTED` & local laptop timings; E5 cross-user test uses in-memory Prisma stub.** | Run multi-worker Uvicorn comparison or cloud probe if making scalability claims; test cross-user isolation on live local PostgreSQL if desired. |
| **MINOR** | W7 | **Untuned heuristics (`ATS_WEIGHTS`, equal `0.25` hybrid weights, `7-day` cadence); `cloudinary.js` helper unwired; missing UI screenshots (`app_01..app_09.png`).** | Capture anonymized screenshots per `08_figures/SCREENSHOT_CHECKLIST.md`; describe heuristics and unwired helper accurately. |
| **MINOR** | W8 | **`gemini-3.6-flash` latency variability (`8.11 s` vs. `62.36 s` single call) and non-determinism (ignores `temperature`/`top_p`).** | Justifies `AI_SERVICE_TIMEOUT_MS=120000` and explicit `503 AI unavailable` handling. |
| **MINOR** | W9 | **Initial `E1` synthetic generator labelling omission (`6` multi-column PDFs `< 200` words).** | Keep both original (`0.8571`) and corrected (`0.8923`) reported side by side. |
