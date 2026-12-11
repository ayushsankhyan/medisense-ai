# MediSense AI

MediSense AI is a report workspace for uploading, reading, summarizing, and asking evidence-grounded questions about synthetic or personal medical documents. It uses FastAPI, PostgreSQL, SQLAlchemy/Alembic, EasyOCR/PyMuPDF, Gemini, and a React/Vite frontend.

## Features

- JWT registration, sign-in, protected report workspace, and per-user report ownership.
- PDF, PNG, and JPEG uploads with size and content validation.
- Direct text extraction for native PDFs; EasyOCR for scanned PDF pages and images.
- Page-numbered extraction results persisted in PostgreSQL.
- Structured report summaries and report-specific Q&A with retrieved page excerpts.
- Dashboard, report history, statuses, and persisted chat history.

## Prerequisites

- Python 3.14
- Node.js 20 or newer and npm
- PostgreSQL 15 or newer
- A Gemini API key for report summaries and chat

## Start from a fresh clone

From the repository root, create the database and environment file:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-ocr.txt
Copy-Item .env.example .env
```

On macOS/Linux, activate with `source .venv/bin/activate`. Create a PostgreSQL database (for example, `medisense_db`) and edit `.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:your-local-password@localhost:5432/medisense_db
SECRET_KEY=replace-with-a-long-random-local-secret
GOOGLE_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
FRONTEND_ORIGINS=http://localhost:5173
```

`requirements-ocr.txt` adds EasyOCR and PyTorch (a large download). To skip them, install `requirements.txt` instead and set `OCR_ENGINE=gemini` in `.env`, so Gemini transcribes scanned pages.

Never commit `.env` or real medical documents. Generate a local signing key with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

Apply database upgrades and start the API:

```powershell
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

In another terminal, start the frontend:

```powershell
cd frontend
npm ci
npm run dev
```

Open the Vite URL, usually [http://localhost:5173](http://localhost:5173), register, upload a report, run extraction, then view the summary and ask report-specific questions. Swagger is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Deploy

Production runs on two platforms:

```text
Browser ──> Vercel (React static site, frontend/)
              │  VITE_API_BASE_URL
              ▼
        Cloud Run (FastAPI + EasyOCR Docker image, asia-south1)
          ├── Cloud SQL for PostgreSQL   (Unix socket /cloudsql/...)
          ├── Cloud Storage bucket       (private report files)
          ├── Secret Manager             (DATABASE_URL, SECRET_KEY, GOOGLE_API_KEY)
          ├── Gemini API                 (summaries, embeddings, chat)
          └── stdout JSON events ──> Cloud Logging sink ──> BigQuery
```

**Backend (Google Cloud).** Open [Cloud Shell](https://shell.cloud.google.com), clone the repository, and run:

```bash
FRONTEND_ORIGINS=https://YOUR-APP.vercel.app bash deploy/gcp/deploy.sh
```

The script is idempotent: re-run it to ship a new version. It enables the APIs, creates the Artifact Registry repo, Cloud SQL instance (`db-f1-micro`), private bucket, least-privilege service account and secrets, builds the image with Cloud Build, runs `alembic upgrade head` as a Cloud Run job, deploys the service, and connects the BigQuery log sink. It generates the database password and JWT key itself and asks for the Gemini key at a hidden prompt; no secret is printed or committed. Cloud SQL is billed hourly (about $10/month at the smallest tier), so watch the free-trial credit and [set a budget alert](https://console.cloud.google.com/billing/budgets).

**Frontend (Vercel).** Create a Vercel project from this repository with root directory `frontend/` and set `VITE_API_BASE_URL` to the Cloud Run URL the script prints. If the Vercel URL changes, re-run the script with the new `FRONTEND_ORIGINS` (comma-separated, no trailing slash).

**Smoke test.** Check `/health/ready`, create a demo account, upload the synthetic sample, run extraction, generate a summary, and ask about the recorded hemoglobin value.

### Usage analytics (BigQuery)

The API writes anonymous events (`user_registered`, `report_uploaded`, `ocr_finished`, `analysis_finished`, `chat_answered`) as JSON lines on stdout. On Cloud Run these become structured log entries, and the `medisense-events` log sink copies them into the `medisense_analytics` BigQuery dataset. Events carry only whitelisted, non-identifying fields (file type, page count, OCR engine, duration, status, error class); report text, AI output, questions, file names and user identifiers are never included. Example queries are in [deploy/gcp/analytics_queries.sql](deploy/gcp/analytics_queries.sql). Set `ANALYTICS_ENABLED=false` to turn events off.

Existing databases upgrade in place with `python -m alembic upgrade head`. The new summary evidence field is nullable, so previously saved summaries remain readable.

`GEMINI_MODEL` defaults to `gemini-3.5-flash-lite`; `GEMINI_EMBEDDING_MODEL` defaults to `gemini-embedding-001`. Google currently lists these Gemini API models under its free tier, but free-tier quotas can change and may be too small for a public multi-user service. Free-tier API content may be used to improve Google products. Use synthetic documents for public demos; do not submit real medical records with free-tier credentials. Review Google's current [Gemini API pricing and data-use terms](https://ai.google.dev/gemini-api/docs/pricing) before enabling real documents.

## Synthetic sample

Upload `samples/synthetic_lab_report.pdf` to follow the full upload → page extraction → summary → Q&A path. The values are fictional and clearly labeled. Regenerate it with `python samples/generate_sample.py` (requires PyMuPDF, already in the application dependencies).

The upload endpoint accepts `.pdf`, `.png`, `.jpg`, and `.jpeg` files up to 20 MB. Native PDF pages use selectable text when present; scanned pages and images use EasyOCR (or Gemini when `OCR_ENGINE=gemini`). A readable page is persisted with its page number and extraction method. Each user's report routes return 404 for another user's report IDs.

## Tests

Backend tests use an isolated in-memory SQLite database and temporary upload directory; they do not touch the configured PostgreSQL database or require a Gemini key:

```powershell
python -m pytest
```

Frontend tests and production build:

```powershell
cd frontend
npm test
npm run build
```

The RAG service tests stub Gemini while exercising page retrieval, citations, and abstention. End-to-end generation still requires a valid Gemini key.

From `frontend/`, run `npx playwright install chromium` then `npm run test:e2e` for desktop and mobile flows using synthetic API fixtures. The backend test suite separately verifies the real routes and ownership. See the [desktop workspace](docs/screenshots/desktop-dashboard.png) and [mobile report](docs/screenshots/mobile-report.png).

## Architecture

```text
frontend/                  React pages, UI components, query hooks, API client
app/api/routes/            FastAPI auth, upload, extraction, analysis, chat routes
app/services/              File handling, OCR, Gemini analysis, retrieval and chat
app/models/ and schemas/   PostgreSQL entities and API contracts
alembic/versions/          Reviewed database migrations
deploy/gcp/                Cloud Run deploy script and BigQuery example queries
uploads/                   Local development file storage (gitignored)
samples/                   Synthetic portfolio demo input
```

## Privacy and limitations

Uploads are stored on local disk in development (`STORAGE_BACKEND=local`) and in a private Cloud Storage bucket in production (`STORAGE_BACKEND=gcs`). OCR, embedding, summary, and chat calls currently run during HTTP requests. Gemini receives extracted report text for embedding and generation. This app is an educational document assistant, not a diagnostic tool; synthetic files are recommended for public demos.
