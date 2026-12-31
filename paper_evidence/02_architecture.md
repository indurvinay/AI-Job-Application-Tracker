# 02 — System Architecture, Data Flow, and Trust Boundaries (Stage 1)

## 1. Component Summary & Trust Boundaries
| Component | Path | Trust Zone | Responsibilities |
| :--- | :--- | :--- | :--- |
| React 19 SPA | `frontend/` | Untrusted client (browser) | UI views (14 routes), Kanban drag-and-drop, stores JWT in `localStorage` |
| Chrome Extension (MV3) | `chrome-extension/` | Untrusted client (browser) | Scrapes LinkedIn job DOM (`linkedin.com/jobs/*`), reads JWT from open web-app tab, calls `POST /api/applications` |
| Express 5 API Gateway | `backend/src/index.js` | Trusted server boundary | CORS allowlist, `1mb` body limit, rate limiting, strict JWT verification, ownership checks, Multer `5 MB` RAM PDF buffering, outbound email gate, cron scheduler |
| Prisma + PostgreSQL | `backend/prisma/schema.prisma` | Private data tier | Persists `User`, `Application` (including saved AI outputs), `Reminder`, `Notification` |
| FastAPI AI Service | `ai-service/main.py`, `scoring.py` | Internal microservice | Stateless PDF parsing (`pdfplumber`, RAM only), deterministic ATS rules, TF-IDF/keyword matching, `google-genai` calls & Pydantic validation |
| External Services | Google Gemini API, Gmail SMTP, Cloudinary | Third-party external | LLM/embedding inference, outbound email delivery (gated), optional authenticated raw PDF storage |

**Key trust-boundary update (commit `800c2d1`):** FastAPI POST routes now enforce a shared **`X-Service-Key`** header via constant-time `hmac.compare_digest` whenever `SERVICE_API_KEY` is configured (`ai-service/main.py`, `verify_service_key`). Express attaches `X-Service-Key` automatically from `process.env.SERVICE_API_KEY`. `GET /` remains open for uptime probes. **Deployment note:** Set the identical `SERVICE_API_KEY` on both Render services before pushing `800c2d1`.

## 2. Architecture Diagram (Mermaid)
```mermaid
flowchart LR
    subgraph Client ["Client Zone (Untrusted)"]
        SPA["React 19 + Vite SPA\n(Vercel)"]
        EXT["Chrome Extension MV3\n(linkedin.com/jobs/*)"]
    end

    subgraph Backend ["Backend Trust Boundary (Render Node.js)"]
        GW["Express 5 Gateway\nCORS + Rate Limit + JWT + Multer 5MB"]
        CRON["node-cron (08:00 Daily)\n7-Day Follow-Up Sweep"]
    end

    subgraph Data ["Data Tier"]
        DB[("PostgreSQL (Supabase)\nvia Prisma 6")]
        CLD["Cloudinary\n(authenticated raw helper;\nnot wired to route)"]
    end

    subgraph AI ["AI Microservice (Render Python)"]
        FA["FastAPI\n(X-Service-Key + CORS)"]
        SC["scoring.py\npdfplumber + ATS + TF-IDF"]
    end

    subgraph External ["External Providers"]
        GEM["Google Gemini API\n(google-genai)"]
        SMTP["Gmail SMTP\n(Nodemailer)"]
    end

    SPA -->|"HTTPS REST + Bearer JWT"| GW
    EXT -->|"POST /api/applications + Bearer JWT"| GW
    GW -->|"Prisma ORM"| DB
    GW -.->|"helper available"| CLD
    GW -->|"multipart/form-data\nAI_SERVICE_TIMEOUT_MS (30s)"| FA
    FA --> SC
    FA -->|"HTTPS + GEMINI_API_KEY"| GEM
    CRON -->|"findMany / create Reminder"| DB
    CRON -->|"EMAIL_USER/PASS"| SMTP
    GW -->|"ONLY if confirmSendEmail=true\nAND ALLOW_OUTBOUND_EMAIL=true"| SMTP
```

## 3. Sequence Diagram — Resume Analysis Flow (`POST /api/ai/analyze`)
```mermaid
sequenceDiagram
    actor U as User (Browser)
    participant FE as React SPA
    participant BE as Express 5 Gateway
    participant DB as PostgreSQL (Prisma)
    participant AI as FastAPI + scoring.py
    participant GM as Google Gemini API

    U->>FE: Upload PDF (<=5MB) + paste JD
    FE->>BE: POST /api/ai/analyze (multipart, Bearer JWT)
    BE->>BE: rateLimit (60/15m) -> protect (JWT verify) -> Multer RAM check
    alt Missing/invalid JWT
        BE-->>FE: 401 Unauthorized
    else Valid JWT & PDF
        BE->>AI: POST /analyze (multipart, timeout AI_SERVICE_TIMEOUT_MS=30s)
        AI->>AI: inspect_pdf_and_extract (io.BytesIO, no disk write)
        AI->>AI: compute_keyword_overlap + compute_tfidf_cosine
        alt GEMINI_API_KEY configured
            AI->>GM: embed_content (text-embedding-004)
            AI->>GM: generate_content (gemini-3.6-flash, delimited data, JSON mode)
            GM-->>AI: JSON rubric (validated via AnalysisLLMOutput Pydantic model)
        else Unconfigured or API error
            AI->>AI: llm_status = "unconfigured" / "unavailable" (no fake data)
        end
        AI-->>BE: hybrid score + separate method scores + missing_skills
        opt applicationId provided & owned by req.userId
            BE->>DB: prisma.application.update(aiScore, aiAnalysis)
            BE->>DB: prisma.notification.create(...)
        end
        BE-->>FE: 200 OK (JSON)
    end
```

## 4. Entity-Relationship Diagram (`backend/prisma/schema.prisma`)
```mermaid
erDiagram
    User ||--o{ Application : "owns (userId)"
    User ||--o{ Reminder : "receives (userId)"
    User ||--o{ Notification : "receives (userId)"
    Application ||--o{ Reminder : "triggers (applicationId)"

    User {
        Int id PK
        String name
        String email UK
        String password "bcrypt hash"
        DateTime createdAt
    }
    Application {
        Int id PK
        Int userId FK
        String company
        String role
        String status "default 'Applied'"
        String salary "nullable"
        String notes "nullable"
        String jobDescription "nullable"
        String resumeUrl "nullable"
        String applicationLink "nullable"
        Int aiScore "nullable"
        String aiAnalysis "JSON text, nullable"
        String aiCoverLetter "nullable"
        String aiInterviewQuestions "JSON text, nullable"
        String atsCheckResult "JSON text, nullable"
        String aiColdEmail "nullable"
        DateTime appliedDate "default now()"
        DateTime followUpDate "nullable"
        DateTime createdAt
        DateTime updatedAt
    }
    Reminder {
        Int id PK
        Int applicationId FK
        Int userId FK
        DateTime sentAt "nullable"
        String type "e.g. FOLLOW_UP"
    }
    Notification {
        Int id PK
        Int userId FK
        String type "INFO | SUCCESS | WARNING"
        String message
        Boolean read "default false"
        DateTime createdAt
    }
```

## 5. Notable Architectural Notes
- **Serverless guard:** `backend/src/index.js:72-77` skips `startCronJobs()` and `app.listen()` when `process.env.VERCEL` is set; production backend runs continuously on Render (port `10000` in Render log).
- **In-memory PDF lifecycle:** Neither Multer (`backend/src/middleware/upload.js`) nor `pdfplumber` (`ai-service/scoring.py:104-105`) writes candidate PDFs to local disk.
- **Database lock alignment:** Both `backend/prisma/schema.prisma:6` and `backend/prisma/migrations/migration_lock.toml` specify `postgresql`.
