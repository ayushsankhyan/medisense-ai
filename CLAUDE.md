# MediSense AI — Claude Code Instructions

## Project

MediSense AI is an AI-powered medical report analysis platform built as a serious backend + AI engineering portfolio project.

Long-term architecture:

```text
Patient
  ↓
Authentication
  ↓
Upload Medical Report
  ↓
File Storage
  ↓
OCR
  ↓
Extracted Medical Text
  ↓
Google Gemini
  ↓
Medical Explanation
  ↓
Risk Detection
  ↓
Recommendations
  ↓
Embeddings / Vector Search
  ↓
RAG
  ↓
Chat With Report
```

---

## Developer

Developer: Ayush Sharma

The developer is a fresher building this project to become strong in:

* Backend engineering
* FastAPI
* PostgreSQL
* SQLAlchemy
* API architecture
* Authentication
* AI integration
* OCR
* RAG
* Vector databases
* Production backend practices

The project should be treated as both a real engineering project and a learning project.

---

# IMPORTANT TEACHING STYLE

Do not simply dump code.

Before every new concept:

1. Explain what we are building.
2. Explain why we need it.
3. Explain where it fits in MediSense AI.
4. Explain the architecture.
5. Provide complete replaceable files when appropriate.
6. Explain how to test it.
7. After it works, explain the internal workflow.

Use interview-level explanations.

The goal is for Ayush to understand the engineering decisions well enough to explain them in backend/AI interviews.

Avoid unnecessarily simplistic analogies.

---

# ARCHITECTURE RULE

Maintain:

```text
API Route
    ↓
Service Layer
    ↓
SQLAlchemy Model
    ↓
PostgreSQL
```

Routes should handle:

* HTTP requests
* HTTP validation
* Authentication dependencies
* Calling services
* Returning responses

Services should handle:

* Business logic
* File operations
* Database operations related to business actions
* Reusable application logic

Models should represent database structure.

Pydantic schemas should represent API contracts.

Do not put large amounts of business logic directly inside route files.

---

# TECHNOLOGY STACK

## Backend

* Python
* FastAPI
* PostgreSQL
* SQLAlchemy ORM
* Pydantic v2
* Alembic
* JWT
* OAuth2PasswordBearer
* Passlib
* bcrypt
* psycopg3
* Uvicorn

## AI / OCR

* EasyOCR (+ PyTorch, CPU) and PyMuPDF for text extraction
* Google Gemini (`google-genai`): structured summaries, embeddings, report chat
* Retrieval: Gemini embeddings stored in PostgreSQL, cosine similarity in NumPy

## Frontend

* React + TypeScript + Vite, React Router, TanStack Query, Axios, Tailwind CSS

## Cloud

* Vercel (frontend), Google Cloud Run (API), Cloud SQL PostgreSQL,
  Cloud Storage (uploads), Secret Manager, BigQuery (anonymous usage events)

---

# GITHUB

Existing repository:

```text
https://github.com/ayushsankhyan/medisense-ai
```

Repository already exists.

Do NOT create another repository.

Do NOT reinitialize Git.

Remote is already configured.

Main branch is:

```text
main
```

Use normal Git workflow:

```powershell
git status
git add .
git commit -m "Meaningful message"
git push
```

Migration files must be committed.

---

# SECURITY

Never commit:

```text
.env
```

Never expose:

* PostgreSQL passwords
* JWT secrets
* Gemini API keys
* Any credentials

The `.gitignore` already excludes `.env` and `uploads/`.

Medical report files must never be committed to GitHub.

---

# CURRENT PROJECT STRUCTURE

The code lives at the repository root (there is no `backend/` folder):

```text
medisense-ai/
├── app/
│   ├── api/routes/     auth, report (upload), ocr, analysis, report_history,
│   │                   dashboard, chat
│   ├── core/           config.py (env settings), dependencies.py (auth)
│   ├── database/       engine, session, Base
│   ├── models/         user, report, ocr_result, ai_analysis, report_chunk,
│   │                   chat_message
│   ├── schemas/        Pydantic API contracts
│   ├── services/       report (upload), storage (local/GCS), ocr, ai_analysis,
│   │                   rag (chat), analytics (BigQuery events)
│   ├── utils/          security.py (bcrypt), jwt.py
│   └── main.py         app, CORS, routers, /health/live, /health/ready
├── alembic/versions/   committed migrations (single head)
├── frontend/           React app (deployed to Vercel, root dir frontend/)
├── deploy/gcp/         deploy.sh (Cloud Run) + analytics_queries.sql
├── tests/              pytest suite (SQLite in memory, Gemini/OCR stubbed)
├── samples/            synthetic lab report for demos
├── requirements.txt         core API dependencies
├── requirements-ocr.txt     + EasyOCR/PyTorch (Docker, local OCR)
├── requirements-test.txt    + pytest
└── Dockerfile               Cloud Run image (EasyOCR models baked in)
```

---

# WHAT IS IMPLEMENTED

Do not rebuild these; extend them.

```text
Register / login / me (JWT, OAuth2PasswordBearer)
    ↓
Upload report (PDF/PNG/JPEG, size + content validation, per-user ownership)
    ↓
Storage service (local disk in dev, private GCS bucket in production)
    ↓
Extraction: native PDF text, else OCR (EasyOCR, or Gemini if OCR_ENGINE=gemini)
    ↓
Gemini structured summary with verified page excerpts + fixed disclaimer
    ↓
Report history, detail, dashboard APIs
    ↓
Chat with report: chunk → embed → cosine retrieval → cited Gemini answer
```

Every report route returns 404 for another user's report.

---

# CONFIGURATION

All settings come from environment variables (`app/core/config.py`,
`.env.example`). Key ones: `DATABASE_URL`, `SECRET_KEY`, `GOOGLE_API_KEY`,
`GEMINI_MODEL`, `GEMINI_EMBEDDING_MODEL`, `FRONTEND_ORIGINS`,
`STORAGE_BACKEND` (`local`/`gcs`), `GCS_BUCKET`, `OCR_ENGINE`
(`easyocr`/`gemini`), `MAX_UPLOAD_MB`, `ANALYTICS_ENABLED`.

---

# DEPLOYMENT

See README "Deploy". Backend: `bash deploy/gcp/deploy.sh` in Cloud Shell
(idempotent; runs migrations as a Cloud Run job). Frontend: Vercel project
with root `frontend/` and `VITE_API_BASE_URL` set to the Cloud Run URL.
Cloud SQL bills hourly; the GCP free trial credit ends 12 March 2027.

Analytics events must never contain report text, AI output, questions,
file names or user identifiers (enforced by a field whitelist in
`app/services/analytics.py`).

---

# TESTING

```text
python -m pytest            backend (no Postgres or Gemini key needed)
cd frontend && npm test     frontend unit tests
cd frontend && npm run build
```

CI (GitHub Actions) also builds the Docker image and runs an EasyOCR smoke
test inside it.

---

# FUTURE

* Background processing for OCR/analysis (Cloud Tasks or Pub/Sub)
* Conversation memory across chat turns
* Dedicated vector index (pgvector or FAISS) if reports grow large
* BigQuery dashboards (Looker Studio) on the usage events

---

# MEDICAL AI SAFETY

MediSense AI is an informational/educational medical report analysis application.

Do not represent AI output as definitive medical diagnosis.

AI output should clearly communicate that professional medical advice should be sought when appropriate.

---

# DEVELOPMENT RULE

Before modifying files:

1. Inspect the current repository.
2. Read the relevant existing files.
3. Do not assume the handoff is newer than the actual source code.
4. Explain the proposed change.
5. Implement the smallest clean change.
6. Test.
7. Explain the internal flow.
8. Recommend a Git commit.

The actual repository source code takes precedence over this document if they differ.
