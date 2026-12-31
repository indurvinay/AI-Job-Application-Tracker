# 00 — Repository & Environment Snapshot (Stage 1 — Updated Post Step B)

> **Purpose:** Frozen baseline snapshot for Stage 2/3 IEEE conference paper evaluation. Generated strictly from live commands on `2026-12-30`. Contains **no** secrets or personal credentials.

## 1. Frozen Git Snapshot
- **Frozen Commit Hash:** `8696c123c1ba0cdf9ece231ce5aeeccf2f5c869e` (short: `8696c12`)
- **Commit Subject:** `fix(freeze): return 400/413/403 on upload and CORS errors, allow env rate-limit override for E4`
- **Previous Commits:** `800c2d1` (Step B fixes), `9ec41e0` (column gutter detector)
- **Remote Push Status:** Commits `800c2d1` and `8696c12` are **local only** (not yet pushed to `origin/main` so live Render stays up until `SERVICE_API_KEY` is synced). Secret check returned `CLEAN (0 hits)`, tracked `.env`: `NONE`.
- **Clean-Clone Verification (`8696c12`):** Python `ai-service/tests` → `13/13 OK` (`0.789s`); Backend `npm ci` (`CLEAN_NPM_CI_RC=0`, `173 packages`) + `npm test` → `6/6 PASS` (`1.52s`, `CLEAN_NPM_TEST_RC=0`). *(Note: an earlier `npm ci --silent` invocation returned exit `1`, did not reproduce without `--silent`.)*

## 2. Host Hardware & OS
- **OS:** Microsoft Windows 11 Home Single Language, Version `10.0.26300`, `64-bit`
- **CPU:** `Intel(R) Core(TM) i3-10110U CPU @ 2.10GHz` (`2` physical cores, `4` logical processors)
- **RAM:** `7.84 GB`
- **Node.js / npm:** `v24.11.1` / `11.6.2`
- **Python:** `Python 3.14.0`

## 3. Model IDs (Code Defaults)
Verified from `ai-service/main.py`:
- **Generative model default (`GEMINI_MODEL`):** `gemini-3.6-flash`
- **Embedding model default (`GEMINI_EMBED_MODEL`):** `gemini-embedding-2` (replaces shut-down `text-embedding-004`)
- **Live `gemini-embedding-2` probe (`2026-12-30`):** `EMBEDDING_COSINE: 86.82`, `EMBEDDING_STATUS: ok` (using local `ai-service/.env` key; key value not printed)

## 4. Pinned & Verified `ai-service/requirements.txt`
| Package | Pinned Version | Notes |
| :--- | :--- | :--- |
| `fastapi` | `0.124.2` | Matches tested Python `3.14.0` env |
| `uvicorn` | `0.38.0` | Matches tested env |
| `python-multipart` | `0.0.20` | Matches tested env |
| `pdfplumber` | `0.11.9` | Matches tested env |
| `google-genai` | `1.66.0` | Unified Google GenAI SDK |
| `pydantic` | `2.12.5` | Schema validation |
| `python-dotenv` | `1.2.1` | Env loader |
| `httpx` | `0.28.1` | Required for FastAPI `TestClient` |
| `requests` | `2.32.5` | Required for live HTTP benchmarks |

*(Clean-clone + fresh venv verification PASSED on `800c2d1`: cloned into a temp directory, installed `ai-service/requirements.txt` into a fresh `.venv_ai`, and ran `python -m unittest discover -s ai-service/tests -v` → `Ran 13 tests in 0.728s`, `OK`, exit `0`. Note: clean `npm ci` for `backend/`/`frontend/` was not re-run in this check.)*
