# 11 — Stage 5 Hostile Self-Audit (ICCICSS 2027 Peer-Review Readiness)

> **Auditor role:** Skeptical IEEE conference peer reviewer.  
> **Integrity rule:** Zero files inside `paper_evidence/raw/` were modified or overwritten. Zero Gemini API calls were made. Zero PII from `paper_evidence/all resumes/` was printed. Only documentation drift and figure layout bugs were fixed.  
> **Overall verdict (current state):** **NOT SUBMISSION-READY (`MAJOR REVISION / REJECT` risk)** until the critical blockers in Section 5 are closed.

---

## 1. Independent Re-Run & Raw-File Reconciliation Table

Every completed experiment was independently recomputed read-only from raw CSV/JSON artifacts (or live non-destructive test re-run for E5) on `2026-12-31`:

| Experiment | Metric / Check | Reported Value (`06_results.md` / JSON) | Independent Stage 5 Recomputation | Match? | Method Used |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **E1** (synthetic `N=100`) | Orig micro TP/FP/FN/TN | `81 / 24 / 3 / 1292` | `81 / 24 / 3 / 1292` | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | Orig micro P / R / F1 | `0.7714 / 0.9643 / 0.8571` | `0.7714 / 0.9643 / 0.8571` | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | Orig macro-F1 | `0.8810` | `0.8810` | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | Corr `LOW_WORD_COUNT` GT micro | `87 / 18 / 3 / 1292` (P `0.8286`, R `0.9667`, F1 `0.8923`) | `87 / 18 / 3 / 1292` (P `0.8286`, R `0.9667`, F1 `0.8923`) | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | Corr `LOW_WORD_COUNT` GT macro-F1 | `0.9048` | `0.9048` | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | `TABLE_DETECTED` TP/FP/FN/TN | `3 / 0 / 3 / 94` (R `0.5000`, F1 `0.6667`) | `3 / 0 / 3 / 94` (R `0.5000`, F1 `0.6667`) | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | Exact-match cases (orig & corr) | `91 / 100` | `91 / 100` (both orig and corr) | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | Multi-column word counts (`< 200`) | `[124, 125, 123, 123, 124, 126]` | `E1_089=124, E1_090=125, E1_091=123, E1_092=123, E1_093=124, E1_094=126` | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (synthetic `N=100`) | Clean control scores (`n=16`) | `clean_median = 100` | `[min=100, med=100.0, max=100]` | Exact | Recomputed from `e1_synthetic_cases.csv` |
| **E1** (ext unlabelled `n=19`) | Score `[min, median, max]` & flags | `[0, 80, 100]`, 12 warning types | `[0, 80, 100]`, `0` flag-count diffs | Exact | Recomputed from `e1_external_unlabelled_scan.csv` |
| **E2** (offline `n=36`) | `median_human` vs `r1,r2,r3` | `36` pairs | `0` mismatches | Exact | Recomputed from `e2_offline_scores.csv` |
| **E2** (offline `n=36`) | Exact 3-way agreement | `32 / 36` | `32 / 36` (`P03:(2,3,3)`, `P21:(3,2,3)`, `P22:(1,2,2)`, `P33:(3,3,2)`) | Exact | Recomputed from `e2_offline_scores.csv` |
| **E2** (offline `n=36`) | Pairwise Spearman ρ (`R1–R2`, `R1–R3`, `R2–R3`) | `0.9779`, `0.9779`, `0.9902` | `0.9779`, `0.9779`, `0.9902` | Exact | **`scipy.stats.spearmanr`** |
| **E2** (offline `n=36`) | Ordinal Krippendorff's α | `0.9817` | `0.9817` *(sanity: perfect=`1.0`, random-cycle=`-0.4583`)* | Exact | Independent coincidence-matrix formula (Hayes & Krippendorff 2007) |
| **E2** (offline `n=36`) | `keyword_overlap` / `tfidf_cosine` vs median | `0.9672` / `0.9640` (`Δρ = -0.0032`) | `0.9672` / `0.9640` (`Δρ = -0.0032`) | Exact | **`scipy.stats.spearmanr`** |
| **E4** (`/api/ai/ats-check`) | `initial_10` (`n=10`) | `err=0.0%`, `json=100.0%`, `med=240.53`, `max=466.21` | `err=0.0%`, `json=100.0%`, `min=195.30`, `med=240.53`, `max=466.21` | Exact | Recomputed from `e4_ats_check_raw.csv` (`p95` omitted per protocol) |
| **E4** (`/api/ai/ats-check`) | `warm c=1` (`n=30`) | `min=177.62`, `med=220.52`, `p95=273.00`, `max=335.04` | `min=177.62`, `med=220.52`, `p95_lin=273.00` (`nr=277.50`), `max=335.04` | Exact | Linear-interpolated `np.percentile(..., 95)` |
| **E4** (`/api/ai/ats-check`) | `warm c=5` (`n=30`) | `min=209.83`, `med=1033.48`, `p95=1268.93`, `max=1301.38` | `min=209.83`, `med=1033.48`, `p95_lin=1268.93` (`nr=1273.63`), `max=1301.38` | Exact | Linear-interpolated `np.percentile(..., 95)` |
| **E4** (`/api/ai/ats-check`) | `warm c=10` (`n=30`) | `min=241.96`, `med=2042.48`, `p95=2181.25`, `max=2332.24` | `min=241.96`, `med=2042.48`, `p95_lin=2181.25` (`nr=2182.66`), `max=2332.24` | Exact | Linear-interpolated `np.percentile(..., 95)` |
| **E5** (`backend npm test`) | Live re-run of 6 security/reminder tests | `6 pass, 0 fail` (`e5_security_results.json`) | `6 pass, 0 fail`, `1355.12 ms`, exit `0` | Exact | Live command `npm test` in `backend/` |

*Subtle statistical note for the camera-ready paper:* `E4` `p95` uses linear interpolation (`numpy.percentile`), whereas nearest-rank `p95` is slightly higher (`277.50`, `1273.63`, `2182.66` ms). State the quantile definition explicitly in the paper.

*Subtle `E1` observation:* `exact_match` remains `91/100` both before and after fixing `LOW_WORD_COUNT` because the same `6` multi-column PDFs still carry `3` heading FPs each (`MISSING_EXPERIENCE`, `MISSING_EDUCATION`, `MISSING_SKILLS`), alongside the `3` horizontal-rule `TABLE_DETECTED` FNs (`6 + 3 = 9` non-exact PDFs).

---

## 2. Documentation Drift & Visual Defects Found and Fixed

| File | Drift / Defect Found | Fix Applied (Docs / Plot Script Only) |
| :--- | :--- | :--- |
| `paper_evidence/00_snapshot.md` | Still stated `800c2d1` and `8696c12` were "local only"; contradictory note saying `clean npm ci ... was not re-run`. | Updated to show `800c2d1`, `8696c12`, and `877b83d` pushed to `origin/main`, reconciled clean-clone note. |
| `paper_evidence/01_features.md` | Missing row number `#26`; rows `#4`, `#11`, `#27` had stale pre-E5 / pre-push status notes. | Renumbered `#27 → #26`; updated `#4` (`PARTIAL`, stubbed 10/10 vs live Postgres `NOT MEASURED`), `#11` (`tested`), `#26` (synced & pushed). |
| `paper_evidence/02_architecture.md` | Sequence diagram still named shut-down **`text-embedding-004`** instead of **`gemini-embedding-2`**; missing `X-Service-Key` label; stale push note. | Updated diagram to `gemini-embedding-2` and `X-Service-Key`; updated Render sync note. |
| `paper_evidence/03_api.md` | FastAPI `GET /` table row omitted `service_key_required`; `POST /analyze` row omitted `embedding_status`, `embed_model`, `401`. | Updated both table rows to match live `ai-service/main.py` and the note directly above the table. |
| `paper_evidence/05_protocol.md` | Status banner still read `"NO Stage 3 experiments executed yet"` and `"STOP — Waiting for 'run Stage 3'"`. | Updated status banner & footer to reflect Stage 3 partial execution and live-Gemini pause pending `reviewer.xlsx` resolution. |
| `evaluation/build_stage4_figures_and_results.py` | Visual inspection caught: `fig1` legend overlapping `LOW_WC`/`HIGH_WC` bar tops; `fig2` and `fig4` titles clipped at right margin. | Moved `fig1` legend above plot (`ncol=2`); wrapped `fig2` and `fig4` titles onto 2 lines; regenerated PNGs and visually re-inspected (all 4 clean). |

*Not edited:* `paper_evidence/raw/*` (untouched), `ai-service/*`, `backend/*`, `frontend/*`, `paper_evidence/sheets/*`.

---

## 3. Proof-Portability Audit (`paper_evidence/10_claims.csv`)

Auditing every row `C01`–`C23` against **externally reproducible artifacts inside the repo**:

- **Portable & Verified (`C01`–`C05`, `C07`–`C13`, `C15`–`C16`, `C19`, `C22`):** Point to committed source files, portable raw stdout/JSON/CSV outputs inside `paper_evidence/raw/`, or reproducible scripts inside the repo (`C02` → `c02_backend_clean_clone.txt`, `C03` → `c03_ai_service_clean_clone.txt` with OS username redacted, `C04` → `c04_gemini_embedding2_probe.json`).
- **Honest Non-Claim / Partial / Untested Labels (`C06`, `C14`, `C17`, `C18`, `C20`, `C21`, `C23`):** Properly flagged `PARTIAL`, `NOT MEASURED`, `UNTESTED HYPOTHESIS`, or `NOT IMPLEMENTED`. *(Update post-run: `C21` reflects the paced 18-call partial batch — `1/5` `cover-letter` `200`, remaining `17/18` returned `503` via Express 30 s timeout or `cold-email` `prisma.user.findUnique()` before FastAPI.)*

---

## 4. Complete Hostile-Reviewer Weakness Matrix

| Severity | ID | Weakness | Impact on ICCICSS 2027 Review |
| :---: | :-: | :--- | :--- |
| **CRITICAL** | W1 | **Core AI claims are `NOT MEASURED`:** `embedding_cosine`, `llm_rubric`, 4-way `hybrid_full`, LLM repeat-run SD/range/ICC (E2), all of E3 (cover letters + claim audit), all 4 E4 LLM latencies, and E5 live prompt-injection probes. | Cannot claim the hybrid AI matcher, cover-letter studio, or prompt-injection guard work empirically. |
| **CRITICAL** | W2 | **`evaluation/e2_pairs.json` rejected `36/36` (`Yes=0, No=36`):** kept unchanged as `"v1 pilot, rejected by reviewer 36/36"`. Clean draft `evaluation/e2_pairs_v2.json` + blank sheets created from reviewer comments only (NOT scored). | Reviewers will dismiss v1 as a toy benchmark; v2 requires independent review and re-rating by 3 non-author raters. |
| **CRITICAL** | W3 | **Rater independence & missing metadata:** `rater_2.xlsx` is completed by first author `Indur Vinay` (system builder); `reviewer.xlsx`, `rater_1.xlsx`, `rater_3.xlsx` have blank `Instructions` metadata. | Violates blind independent evaluation; exact agreement (`32/36`, α = `0.9817`) and `keyword_overlap` `ρ = 0.9672` lack credibility as generalizable evidence. |
| **CRITICAL** | W4 | **E1 real-world set incomplete & unlabelled:** `paper_evidence/all resumes/` contains `19` PDFs (`1` short of required `20`, plus 5 `.docx`, 1 `.jpg`, 1 `.png`), and `e1_label_check.csv` is header-only (`1` line). | Real-world ATS P/R/F1 are `NOT MEASURED`; only programmatic synthetic PDFs have metrics. |
| **CRITICAL** | W5 | **E3 human claim audit empty (`e3_faithfulness_audit.csv` = header-only, `1` line).** | Cannot report hallucination / unsupported-claim rate for generated cover letters. |
| **MAJOR** | W6 | **All 14 entries in `09_related_work.md` are `CANDIDATE — re-check` (unopened full text).** | Citing unverified DOIs/venues risks citation errors or desk rejection. |
| **MAJOR** | W7 | **`TABLE_DETECTED` recall is `0.50` (`3/6`):** `pdfplumber.extract_tables()` missed `3/3` horizontal-rule-only tables. | Weakens ATS table-detection claim; must be reported transparently as a limitation or fixed in a *post-study* future-work version. |
| **MAJOR** | W8 | **Two-column heading merging causes `18` persistent FPs (`6` each on `MISSING_EXPERIENCE`, `EDUCATION`, `SKILLS`).** | Line-anchored regexes fail whenever `pdfplumber` flattens side-by-side columns onto one line. |
| **MAJOR** | W9 | **Missing software-centric bias adjustment:** `MISSING_GITHUB` flagged `12/19` and `MISSING_LINKEDIN` flagged `11/19` unlabelled external PDFs (and `1/19` returned `SCANNED_OR_UNREADABLE`, no OCR). | Penalizes non-software resumes and image-based scans unfairly; note scope explicitly. |
| **MAJOR** | W10 | **E4 queueing hypothesis `UNTESTED` & local-only laptop hardware:** `220 → 1033 → 2042 ms` (`c=1 → 5 → 10`) measured on local Windows 11 `i3-10110U` (2C/4T, 7.84 GB RAM), excluding Render cold starts, TLS, and Supabase latency; single-worker `pdfplumber` explanation untested vs. multi-worker Uvicorn. | Cannot generalize latency claims to cloud production without cloud timings or worker-count ablation. |
| **MAJOR** | W11 | **E5 cross-user test uses in-memory `PrismaClient` stub (`run_e5_cross_user.js`), NOT real PostgreSQL.** | Does not exercise Prisma query generation, SQL types, or foreign-key constraints against PostgreSQL. |
| **MAJOR** | W12 | **Resolved (`C02–C04` portable logs saved):** `c02_backend_clean_clone.txt`, `c03_ai_service_clean_clone.txt` (OS path redacted), and `c04_gemini_embedding2_probe.json` committed inside `paper_evidence/raw/`. | Closed. |
| **MAJOR** | W18 | **New bugs exposed by live 18-call E4/E5 run:** (a) Express `AI_SERVICE_TIMEOUT_MS=30000` timed out on `12/13` live `gemini-3.6-flash` calls reaching FastAPI (`4/5` cover-letter, `5/5` interview-prep, `3/3` INJ); (b) `aiController.js:260` (`cold-email`) calls `prisma.user.findUnique()` even when `confirmSendEmail=false` AND **leaks a raw Prisma stack trace** inside HTTP `503` `detail`; (c) `cover-letter`/`interview-prep`/`cold-email` ignore JSON `resume`/`resumeText` and only forward multipart PDF `req.file`. | Must fix (in a post-freeze repair branch, outside this evidence run) before production hardening or full E3/E4 completion. |
| **MINOR** | W13 | **Initial synthetic generator labelling error (`6/6` multi-column PDFs had `123–126` words `< 200`).** | Already mitigated by reporting original (`0.8571`) and corrected (`0.8923`) side by side; never hide original. |
| **MINOR** | W14 | **Untuned engineering heuristics:** `ATS_WEIGHTS`, equal `0.25` hybrid weights, and `7-day` cron cadence lack empirical calibration. | Acceptable if framed as untuned baseline design rather than optimal weights. |
| **MINOR** | W15 | **`_detect_multi_column` previously tuned on `benchmark_v2.py`.** | `benchmark_v2.py` is excluded from E1, but real-world column generalization remains `NOT MEASURED`. |
| **MINOR** | W16 | **Missing frontend clean-clone `npm ci`, missing app UI screenshots (`08_figures/app_*.png`), and unwired `cloudinary.js` helper.** | Paper needs anonymized app screenshots (`SCREENSHOT_CHECKLIST.md`) and accurate implementation claims (`cloudinary.js` is helper-only). |
| **MINOR** | W17 | **Small sample sizes (`E2 n=36, 3 raters`; `E1 n=6/defect`) & `gemini-3.6-flash` non-determinism (ignores `temperature`/`top_p`).** | Wide CIs and potential silent model drift over time; log UTC date + exact model ID on every live run. |

---

## 5. Prioritized Pre-Submission Checklist (Deadline: 25 January 2027)

1. **Close E1 external set:** Convert `1` anonymized `.docx` in `paper_evidence/all resumes/` → PDF (reaches `20/20` PDFs), fill `paper_evidence/sheets/e1_label_check.csv` with `creator` + verified ground-truth labels (zero PII), then compute separate external P/R/F1.
2. **Fix E2 dataset quality (Recommended: Option A):** Rewrite `evaluation/e2_pairs.json` into realistic, multi-section resumes (remove `Prisma` from Python JD `P07–P11`, remove negative disclaimers, reduce 1-to-1 keyword mirroring), have an independent reviewer re-check, regenerate all 3 rater sheets, and have **3 independent non-author raters** (with filled metadata!) rate them blind. *(Option B: explicitly authorize running Gemini on current pairs as a disclosed pilot study.)*
3. **Run live Gemini evaluations (within `<= 18` gen calls/day, `<= 4`/min):** E2 (`embedding_cosine`, `llm_rubric`, `hybrid_full`, `K=3` repeat variance), E3 (`20` cover letters + embeddings + human `e3_faithfulness_audit.csv`), E4 (4 LLM endpoints + 5 concurrent `/analyze`), and E5 (`3` live prompt-injection probes).
4. **Upgrade E5 & portable proofs:** Run `run_e5_cross_user` against a throwaway local PostgreSQL database; save clean stdout outputs for `C02–C04` into `paper_evidence/raw/`.
5. **Finalize paper artifacts:** Verify all URLs/DOIs in `09_related_work.md` by opening each source directly; capture the 9 anonymized UI screenshots in `08_figures/SCREENSHOT_CHECKLIST.md`; supply department/college name and rater backgrounds.
6. **Optional strength boost:** Test Uvicorn `--workers 2` vs `1` on `/api/ai/ats-check` to empirically verify or refute the single-worker queueing hypothesis.
