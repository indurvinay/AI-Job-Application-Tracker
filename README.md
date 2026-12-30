# NexusJob AI — Job Application Tracker

A full-stack job application tracking platform with a React 19 frontend, Node.js/Express 5 + Prisma (PostgreSQL) backend, Python FastAPI resume analysis service (`pdfplumber` + `google-genai`), and a Manifest V3 Chrome extension for saving LinkedIn job listings.

## Implemented Features
- **Authentication & Security:** Strict JWT verification (`401` on missing/invalid tokens), `bcrypt` password hashing, per-user application ownership checks, CORS allowlist, request rate limiting, 5 MB PDF upload limit, and authenticated Cloudinary upload helper.
- **Kanban Pipeline & Analytics:** Track applications across `Applied`, `Interview`, `Offer`, and `Rejected` stages with drag-and-drop (`@hello-pangea/dnd`), Recharts summary stats, and a **Log Application** form (manual logging only — does **not** auto-submit external job portal forms).
- **Weighted ATS Resume Auditing (`POST /api/ai/ats-check`):** Deterministic 0–100 score built strictly from documented checks (contact info, word-boundary section headings, length/page count, embedded tables, images, multi-column heuristic, and unreadable/scanned PDF detection).
- **Multi-Method Resume–JD Matching (`POST /api/ai/analyze`):** Reports separate `keyword_overlap`, `tfidf_cosine`, optional `embedding_cosine`, optional `llm_rubric`, and normalized `hybrid` score. Never returns fabricated scores.
- **AI Writing Tools (`POST /cover-letter`, `/interview-prep`, `/cold-email`):** Proxied end-to-end from React → Express → FastAPI → `google-genai` (model configured via `GEMINI_MODEL`). Returns `503 AI unavailable` when unconfigured or unreachable rather than fake fallback text. Resume/JD text is wrapped in untrusted data delimiters.
- **Outbound Email Safety:** Cold email sending requires **explicit confirmation** (`confirmSendEmail`) AND `ALLOW_OUTBOUND_EMAIL=true` on the backend.
- **7-Day Follow-Up Reminders:** Daily `node-cron` sweep (08:00 AM) creates deduplicated `Reminder` rows and in-app notifications for `Applied` rows older than 7 days.
- **Chrome Extension (Manifest V3):** Saves LinkedIn job title, company, and URL directly to `POST /api/applications` with status `"Applied"` and field `applicationLink`.

## Architecture
- `frontend/` — React 19, Vite 8, Tailwind CSS 4, React Router 7, Recharts, `@hello-pangea/dnd`, Three.js
- `backend/` — Node.js, Express 5, Prisma 6 (`postgresql`), JWT, `bcryptjs`, Multer (5 MB PDF memory storage), `node-cron`, Nodemailer
- `ai-service/` — Python FastAPI, `pdfplumber`, `google-genai`, Pydantic schema validation
- `chrome-extension/` — Manifest V3 extension for `linkedin.com/jobs/*`

## Local Setup

### 1. Environment Variables
Copy each `.env.example` to `.env` and fill real values:
- `backend/.env` — `DATABASE_URL` (PostgreSQL URI), `JWT_SECRET` (strong random string), `AI_SERVICE_URL`, `AI_SERVICE_TIMEOUT_MS` (default `30000`), `ALLOWED_ORIGINS`, `EMAIL_USER`, `EMAIL_PASS`, `ALLOW_OUTBOUND_EMAIL=false`, optional Cloudinary keys.
- `ai-service/.env` — `GEMINI_API_KEY`, `GEMINI_MODEL` (default `gemini-3.6-flash`), `GEMINI_EMBED_MODEL`, `ALLOWED_ORIGINS`.
- `frontend/.env` — `VITE_API_URL` (e.g., `http://localhost:5000/api`).

### 2. Start Services
```bash
# Python AI Service (port 8000)
cd ai-service
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000

# Express Backend (port 5000)
cd backend
npm install
npx prisma db push
npm run dev

# React Frontend (port 5173)
cd frontend
npm install
npm run dev
```

*(For legacy databases containing uppercase `"APPLIED"` status rows, run `backend/prisma/migrate_applied_case.sql` once.)*

### 3. Run Automated Tests
```bash
# Backend unit & reminder deduplication tests
cd backend && npm test

# Python scoring, prompt-injection & API error-behavior tests
python -m unittest discover -s ai-service/tests -v

# Frontend production build check
cd frontend && npm run build
```

## License
MIT
