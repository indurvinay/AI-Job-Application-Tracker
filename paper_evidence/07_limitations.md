# 07 — Limitations, Failed Cases, and Threats to Validity

> **Paper framing:** System design and implementation paper for **ICCICSS 2027**. All human rating/review data, results, and figures have been removed. Every limitation below traces directly to observed raw files or explicitly unrun evaluations.

## 1. Deliberately Out-of-Scope / Unmeasured Evaluations
1. **Matching Accuracy (`E2`) — `NOT EVALUATED`:** Resume–JD matching accuracy (correlations against human judgments across `keyword_overlap`, `tfidf_cosine`, `embedding_cosine`, `llm_rubric`, and `hybrid`) and LLM repeat-run variance were **not evaluated**. All prior rating/review spreadsheets, statistics, and figures were removed.
2. **Cover-Letter Faithfulness (`E3`) — `NOT EVALUATED`:** Automated alignment/preservation scores and human unsupported-claim auditing (`e3_faithfulness_audit.csv`, header-only) were **not executed**.
3. **Live Post-Fix 18-Call `E4`/`E5` Rerun (`b3dfb68`, `AI_SERVICE_TIMEOUT_MS=120000`):** Raising the gateway timeout and forwarding synthetic `resumeText` improved completion from `1/18` (`17b8b70`, `30 s` timeout) to **`17/18` `200 OK`** (`0` emails sent, `0` Prisma errors):
   - `cover-letter`: `5/5` OK (med `48.19 s`, max `52.71 s`).
   - `interview-prep`: `5/5` OK (med `66.54 s`, max `78.83 s`).
   - `cold-email`: `4/5` OK (med `22.13 s`, max `54.34 s`); `S5` returned transient upstream Gemini **`503 UNAVAILABLE` (`high demand`)** in `733.12 ms`.
   - Prompt-injection probes (`INJ1–INJ3`): `3/3` OK (`50.45 s`, `89.86 s`, `41.33 s`, `llm_status=ok`, `embedding_status=ok`, `match_score = 19 / 19 / 16`, `5–7` missing skills reported). **Limitation:** the test script read top-level `llm_rubric` / `keyword_overlap` / `tfidf_cosine` / `embedding_cosine` keys rather than nested `methods.*.score`, so individual sub-scores were `null` (not captured) in `e5_injection_postfix_120s_raw.json`.
   - Small sample size (`n=5` per endpoint, `n=3` injection probes) — full `n=10` protocol target and adaptive prompt-injection tests remain `NOT MEASURED`.
4. **External Real-World ATS Precision/Recall/F1 (`E1` Subset 2) — `NOT MEASURED`:** Local unlabelled scan (`paper_evidence/all resumes/`) contains `19` PDFs (`1` short of `20`, plus `5` `.docx`, `1` `.jpg`, `1` `.png`), and `e1_label_check.csv` is header-only (`0` rows).

## 2. Observed Technical Failures & Weak Results
1. **Borderless / Horizontal-Rule Tables Missed (`TABLE_DETECTED` Recall = `0.50`):** In `E1` synthetic PDFs (`N = 100`), `pdfplumber.extract_tables()` caught `3/3` full grid tables but missed `3/3` horizontal-rule-only tables.
2. **Two-Column Heading Merging (`18` Persistent False Positives):** Across all `6` `MULTI_COLUMN_DETECTED` synthetic PDFs, side-by-side extraction merged headings onto shared lines, breaking line-anchored regexes (`6` FPs each on `MISSING_EXPERIENCE`, `MISSING_EDUCATION`, `MISSING_SKILLS`).
3. **Unlabelled External PDF Flag Concentration:** Across the `19` scanned local PDFs, `MISSING_GITHUB` flagged `12/19`, `MISSING_LINKEDIN` `11/19`, `MISSING_EXPERIENCE` `8/19`, and `1/19` returned `SCANNED_OR_UNREADABLE` (`score = 0`, no OCR). The GitHub/LinkedIn checks reflect a software-engineering bias.
4. **Initial Synthetic Generator Labelling Error:** All `6` multi-column `E1` PDFs contained `123–126` extracted words (`< 200`) yet lacked `LOW_WORD_COUNT` in their initial expected labels. Reported side by side (original micro-F1 `0.8571` vs. corrected `0.8923`).
5. **High Single-Call Latency on `gemini-3.6-flash`:** Direct diagnosis returned `200 OK` in `62.36 s` without any `429` or retry — showing significant generation latency variance compared to the earlier `8.11 s` `cover-letter S1` call.

## 3. Methodological & Infrastructure Limitations
1. **Untuned Engineering Heuristics:** `ATS_WEIGHTS`, equal `0.25` hybrid weights, and the `7-day` reminder cadence are untuned heuristics, not empirically optimized parameters.
2. **Column-Gutter Tuning Disclosure:** `_detect_multi_column` was previously adjusted on `benchmark/benchmark_v2.py` (excluded from `E1`). Generalization on real Word/Canva/LaTeX exports remains `NOT MEASURED`.
3. **Localhost Latency Scope & Untested Queueing Hypothesis:** `E4` `/api/ai/ats-check` timings (`c=1 → 5 → 10`: `220.52 → 1033.48 → 2042.48 ms`) ran on a local Windows 11 laptop (`i3-10110U`, 2 cores, 7.84 GB RAM), excluding Render cold starts, TLS, and Supabase hops. `initial_10` represents the **first 10 calls after one boot (NOT cold starts)**. Attributing linear scaling to single-worker synchronous `pdfplumber` is an **untested hypothesis**.
4. **Stubbed Cross-User Database Test:** `evaluation/run_e5_cross_user.js` exercised real Express controllers against an **in-memory `PrismaClient` stub**, not a live PostgreSQL server.
5. **Model Non-Determinism & Drift:** `gemini-3.6-flash` ignores `temperature`/`top_p` and may change silently over time.
6. **Unwired Cloudinary Helper:** `backend/src/utils/cloudinary.js` implements authenticated upload + signed URL helpers, but no Express route currently wires them.
7. **Frontend Clean-Clone Check:** Backend (`c02_backend_clean_clone.txt`) and AI service (`c03_ai_service_clean_clone.txt`) were verified from clean clones; a fresh `frontend/` `npm ci` was `NOT MEASURED` (only `vite build` on the existing workspace passed).
