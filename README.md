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

- Python 3.11 or newer
- Node.js 20 or newer and npm
- PostgreSQL 15 or newer
- A Gemini API key for report summaries and chat

## Start from a fresh clone

From the repository root, create the database and environment file:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS/Linux, activate with `source .venv/bin/activate`. Create a PostgreSQL database (for example, `medisense_db`) and edit `.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:your-local-password@localhost:5432/medisense_db
SECRET_KEY=replace-with-a-long-random-local-secret
GOOGLE_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash-lite
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
FRONTEND_ORIGINS=http://localhost:5173
```

Never commit `.env` or real medical documents. Generate a local signing key with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

Apply database upgrades and start the API:

```powershell
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

In another terminal, start the frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL, usually [http://localhost:5173](http://localhost:5173), register, upload a report, run extraction, then view the summary and ask report-specific questions. Swagger is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Deploy

The React frontend is Vercel-ready. Create a Vercel project with `frontend/` as its root directory and set `VITE_API_BASE_URL` to the public API URL.

The FastAPI backend has a Dockerfile and Render Blueprint. Create the Render services from `render.yaml`; it provisions PostgreSQL, runs Alembic upgrades before deployment, mounts a persistent upload disk, and probes `/health/live`. Set `GOOGLE_API_KEY` in Render and `FRONTEND_ORIGINS` to the exact frontend origin(s). Keep database and signing secrets in Render's environment settings.

`GEMINI_MODEL` defaults to `gemini-2.5-flash-lite`; `GEMINI_EMBEDDING_MODEL` defaults to `gemini-embedding-001`. Google currently lists these Gemini API models under its free tier, but free-tier quotas can change and may be too small for a public multi-user service. Free-tier API content may be used to improve Google products. Use synthetic documents for public demos; do not submit real medical records with free-tier credentials. Review Google's current [Gemini API pricing and data-use terms](https://ai.google.dev/gemini-api/docs/pricing) before enabling real documents.

## Synthetic sample

Upload `samples/synthetic_lab_report.pdf` to follow the full upload → page extraction → summary → Q&A path. The values are fictional and clearly labeled. Regenerate it with `python samples/generate_sample.py` (requires PyMuPDF, already in the application dependencies).

The upload endpoint accepts `.pdf`, `.png`, `.jpg`, and `.jpeg` files up to 20 MB. Native PDF pages use selectable text when present; scanned pages and images use EasyOCR. A readable page is persisted with its page number and extraction method. Each user's report routes return 404 for another user's report IDs.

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

## Architecture

```text
frontend/                  React pages, UI components, query hooks, API client
app/api/routes/            FastAPI auth, upload, extraction, analysis, chat routes
app/services/              File handling, OCR, Gemini analysis, retrieval and chat
app/models/ and schemas/   PostgreSQL entities and API contracts
alembic/versions/          Reviewed database migrations
uploads/                   Local development file storage (gitignored)
samples/                   Synthetic portfolio demo input
```

## Privacy and limitations

Local upload storage is intended for development and single-instance demos. OCR, embedding, summary, and chat calls currently run during HTTP requests. Gemini receives extracted report text for embedding and generation. This app is an educational document assistant, not a diagnostic tool; synthetic files are recommended for public demos.
