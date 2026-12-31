# 03 — Complete API Specification (Stage 1)

> Every route, method, auth rule, and line number is taken directly from `backend/src/index.js`, `backend/src/routes/*.js`, and `ai-service/main.py`.

## A. Express 5 Backend Gateway (`backend/src/index.js:55-68`)

### Global Middleware
- **CORS:** Allowlist (`http://localhost:5173`, `http://127.0.0.1:5173`, `https://ai-job-application-tracker-eosin.vercel.app`, `ALLOWED_ORIGINS` env, plus `chrome-extension://` and no-`Origin` requests) — `index.js:18-40`.
- **Body limit:** `express.json({ limit: '1mb' })` — `index.js:41`.
- **Rate limits:** `/api/auth` = `30 req / 15 min / IP`; `/api/ai` = `60 req / 15 min / IP` (`429` + `Retry-After`) — `index.js:44-59`.
- **Auth (`protect`):** Bearer JWT signed with `process.env.JWT_SECRET` containing integer `userId`. Missing `JWT_SECRET` → `500`; missing/invalid/expired token → `401` (`backend/src/middleware/auth.js`).

| Group | Method | Path | Auth | Rate Limit | Input | Success Output | Error Codes | Source |
| :--- | :---: | :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| Health | `GET` | `/` | No | No | — | Plain text status | — | `index.js:66-68` |
| Health | `GET` | `/api/health` | No | No | — | `{ status, message }` | — | `index.js:62-64` |
| Auth | `POST` | `/api/auth/register` | No | 30/15m | JSON `{ name?, email, password (>=8) }` | `201 { token, user, message }` | `400`, `409`, `429`, `500` | `authRoutes.js:8` |
| Auth | `POST` | `/api/auth/login` | No | 30/15m | JSON `{ email, password }` | `200 { token, user, message }` | `400`, `401`, `429`, `500` | `authRoutes.js:9` |
| Auth | `GET` | `/api/auth/me` | JWT | 30/15m | — | `200 { id, name, email, createdAt, _count, lastActivity }` | `401`, `404`, `500` | `authRoutes.js:10` |
| Apps | `POST` | `/api/applications` | JWT | No | JSON `{ company, role, status?, salary?, notes?, jobDescription?, applicationLink?, aiScore?, aiAnalysis? }` | `201 Application` | `400`, `401`, `500` | `applicationRoutes.js:16` |
| Apps | `GET` | `/api/applications` | JWT | No | — | `200 Application[]` (owned by `req.userId`) | `401`, `500` | `applicationRoutes.js:17` |
| Apps | `GET` | `/api/applications/:id` | JWT | No | Param `id` | `200 Application` (owner only) | `400`, `401`, `404`, `500` | `applicationRoutes.js:18` |
| Apps | `PUT` | `/api/applications/:id` | JWT | No | Allowlisted JSON fields | `200 Application` (owner only) | `400`, `401`, `404`, `500` | `applicationRoutes.js:19` |
| Apps | `PATCH` | `/api/applications/:id/status` | JWT | No | JSON `{ status }` (`Applied`/`Interview`/`Offer`/`Rejected`) | `200 Application` (owner only) | `400`, `401`, `404`, `500` | `applicationRoutes.js:20` |
| Apps | `DELETE` | `/api/applications/:id` | JWT | No | Param `id` | `200 { message }` (owner only) | `400`, `401`, `404`, `500` | `applicationRoutes.js:21` |
| Stats | `GET` | `/api/dashboard/stats` | JWT | No | — | `200 { stats, chartData }` | `401`, `500` | `dashboardRoutes.js:7` |
| Notif | `GET` | `/api/notifications` | JWT | No | — | `200 Notification[]` (latest 20) | `401`, `500` | `notificationRoutes.js:7` |
| Notif | `PATCH` | `/api/notifications/read-all` | JWT | No | — | `200 { message }` | `401`, `500` | `notificationRoutes.js:8` |
| Notif | `PATCH` | `/api/notifications/:id/read` | JWT | No | Param `id` | `200 Notification` (owner only) | `401`, `404`, `500` | `notificationRoutes.js:9` |
| AI | `POST` | `/api/ai/analyze` (`/:applicationId`) | JWT | 60/15m | Multipart `resume` (PDF ≤5MB) or `resumeText`, `jobDescription` | `200 { message, aiAnalysis, application }` | `400`, `401`, `404`, `429`, `503` | `aiRoutes.js:16-17` |
| AI | `POST` | `/api/ai/cover-letter` (`/:applicationId`) | JWT | 60/15m | Multipart/JSON `resume?`, `jobDescription?`, `company?`, `role?`, `tone?` | `200 { message, coverLetter, tone, model }` | `401`, `404`, `429`, `503` | `aiRoutes.js:19-20` |
| AI | `POST` | `/api/ai/interview-prep` (`/:applicationId`) | JWT | 60/15m | Multipart/JSON `resume?`, `jobDescription?`, `company?`, `role?` | `200 { message, interviewPrep, model }` | `401`, `404`, `429`, `503` | `aiRoutes.js:22-23` |
| AI | `POST` | `/api/ai/ats-check` (`/:applicationId`) | JWT | 60/15m | Multipart `resume` (PDF ≤5MB) | `200 { message, atsCheck }` | `400`, `401`, `404`, `429`, `503` | `aiRoutes.js:25-26` |
| AI | `POST` | `/api/ai/cold-email` (`/:applicationId`) | JWT | 60/15m | Multipart/JSON `resume?`, `jobDescription?`, `company?`, `role?`, `recruiterEmail?`, `confirmSendEmail?` | `200 { message, email, coldEmail, emailDispatched, model }` | `400`, `401`, `403` (email disabled), `404`, `429`, `502`, `503` | `aiRoutes.js:28-29` |
| Log | `POST` | `/api/ai/log-application` | JWT | 60/15m | JSON `{ company, role, salary?, platform?, applicationLink?, jobDescription?, notes? }` | `201 { message, application }` | `400`, `401`, `429`, `500` | `aiRoutes.js:32` |
| AI | `DELETE` | `/api/ai/:id` | JWT | 60/15m | Param `id` | `200 { message }` (owner only) | `401`, `404`, `500` | `aiRoutes.js:34` |

## B. Python FastAPI Microservice (`ai-service/main.py`)
> **Auth note (updated in `800c2d1`):** All FastAPI `POST` routes enforce header `X-Service-Key` matching `SERVICE_API_KEY` via `hmac.compare_digest` when `SERVICE_API_KEY` is set (`401` otherwise). `GET /` remains open for uptime probes and reports `service_key_required`. `/analyze` now also returns `embedding_status` and `embed_model`.

| Method | Path | Input (Form / File) | Output | Error Codes | Source |
| :---: | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | — | `{ status, model, ai_configured, service_key_required }` | — | `main.py:151-157` |
| `POST` | `/ats-check` | `resume` (PDF, ≤5MB) | Weighted score (`0-100`), `score_method`, `score_weights`, `score_breakdown`, `contact_info`, `word_count`, `page_count`, `table_count`, `image_count`, `multi_column_pages`, `passed_checks`, `warnings` | `401` (bad/missing `X-Service-Key`), `413` (>5MB), `422` (missing file) | `main.py:160-171` |
| `POST` | `/analyze` | `job_description`, `resume?` (PDF ≤5MB), `resume_text_input?` | Hybrid & per-method scores (`keyword_overlap`, `tfidf_cosine`, `embedding_cosine`, `llm_rubric`), `weights_used`, `matched_keywords`, `missing_skills`, `required_resume_changes`, `suggestions`, `strengths`, `embedding_status`, `embed_model`, `llm_status`, `model` | `400` (missing JD/text or unreadable PDF), `401`, `413` | `main.py:174-239` |
| `POST` | `/cover-letter` | `job_description?`, `company?`, `role?`, `tone?`, `resume?` | `{ cover_letter, tone, model }` | `413`, `503` (`AI unavailable`) | `main.py:242-274` |
| `POST` | `/interview-prep` | `job_description?`, `company?`, `role?`, `resume?` | `{ questions[], skills[], linkedinTips, model }` | `413`, `503` (`AI unavailable`) | `main.py:277-305` |
| `POST` | `/cold-email` | `job_description?`, `company?`, `role?`, `resume?` | `{ email, model }` | `413`, `503` (`AI unavailable`) | `main.py:308-338` |
