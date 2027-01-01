# Screenshot Checklist for ICCICSS 2027 Paper (`08_figures/`)

Capture clean, anonymized `1920×1080` PNG screenshots from the **live running app** (`https://ai-job-application-tracker-eosin.vercel.app/` or local dev). **Do NOT show real personal emails, phone numbers, resumes, JWTs, or API keys.**

- [ ] `app_01_login.png` — Login page (email/password required, no demo bypass button).
- [ ] `app_02_dashboard.png` — Dashboard with anonymized sample applications and Recharts pipeline summary.
- [ ] `app_03_kanban_board.png` — Kanban board showing drag handle (`GripVertical`), stage dropdown, and cards across `Applied`, `Interview`, `Offer`, `Rejected`.
- [ ] `app_04_ats_check.png` — ATS Format Checker showing real `weighted_rule_checks_v1` breakdown, warnings, and score for a **synthetic** PDF.
- [ ] `app_05_ai_analysis.png` — AI Match Analyzer showing separate `keyword_overlap`, `tfidf_cosine`, `embedding_cosine`, `llm_rubric`, and `hybrid` scores (plus an `AI unavailable` screenshot if demonstrating fault honesty).
- [ ] `app_06_cover_letter.png` — Cover Letter Studio with PDF resume upload input and generated sample for a **synthetic** resume.
- [ ] `app_07_cold_email.png` — Cold Email Dispatcher showing PDF resume upload input and unchecked `confirmSendEmail` checkbox.
- [ ] `app_08_log_application.png` — Renamed **Log Application** page clearly stating no external form is submitted.
- [ ] `app_09_chrome_extension.png` — Chrome Extension popup on a public LinkedIn job page.

*Generated programmatically from raw data (in this folder):*
- `fig1_e1_ats_f1_side_by_side.png`
- `fig2_e4_ats_latency_concurrency.png`
- `fig4_e1_external_unlabelled_flags.png`
