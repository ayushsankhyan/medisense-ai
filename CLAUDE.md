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

* EasyOCR
* Google Gemini
* FAISS
* Torch

## Future

* Embeddings
* Vector Search
* RAG
* Conversation Memory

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

```text
medisense-ai/
│
├── CLAUDE.md
├── PROJECT_HANDOFF.md
├── CURRENT_STATE.md
│
└── backend/
    │
    ├── app/
    │   ├── api/
    │   │   └── routes/
    │   │       ├── auth.py
    │   │       └── report.py
    │   │
    │   ├── core/
    │   │   ├── config.py
    │   │   └── dependencies.py
    │   │
    │   ├── database/
    │   │   └── database.py
    │   │
    │   ├── models/
    │   │   ├── user.py
    │   │   └── report.py
    │   │
    │   ├── schemas/
    │   │   ├── user.py
    │   │   └── report.py
    │   │
    │   ├── services/
    │   │   ├── auth_service.py
    │   │   └── report_service.py
    │   │
    │   ├── utils/
    │   │   ├── security.py
    │   │   └── jwt.py
    │   │
    │   └── main.py
    │
    ├── alembic/
    │   ├── versions/
    │   ├── env.py
    │   ├── script.py.mako
    │   └── README
    │
    ├── uploads/
    ├── tests/
    ├── alembic.ini
    ├── requirements.txt
    ├── .env
    └── .gitignore
```

---

# AUTHENTICATION — COMPLETE

Do NOT rebuild authentication.

Implemented:

```text
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
```

JWT authentication works.

OAuth2PasswordBearer works.

Swagger Authorize works.

Protected endpoints work.

Existing authentication utilities:

```text
backend/app/utils/security.py
backend/app/utils/jwt.py
backend/app/core/dependencies.py
```

---

# DATABASE — COMPLETE

PostgreSQL database:

```text
medisense_db
```

Connection uses:

```text
postgresql+psycopg
```

Configuration comes from `.env`.

SQLAlchemy is working.

---

# ALEMBIC — COMPLETE

Alembic is configured.

Database schema changes must be managed with Alembic.

Do NOT reintroduce:

```python
Base.metadata.create_all(bind=engine)
```

for normal application startup.

Migration workflow:

```text
Modify SQLAlchemy Model
        ↓
alembic revision --autogenerate
        ↓
Review migration
        ↓
alembic upgrade head
        ↓
Verify PostgreSQL
```

Existing report migration:

```text
e1b03eb785a5_create_reports_table.py
```

It has already been applied successfully.

---

# REPORT DOMAIN — IMPLEMENTED

Report model exists:

```text
backend/app/models/report.py
```

Report contains:

```text
id
user_id
original_filename
stored_filename
file_path
file_type
status
uploaded_at
```

Relationship:

```text
User
  ↓
Many Reports
```

---

# REPORT SCHEMA — IMPLEMENTED

File:

```text
backend/app/schemas/report.py
```

Response schema:

```text
ReportResponse
```

Public response fields:

```text
id
original_filename
file_type
status
uploaded_at
```

Internal fields such as:

```text
user_id
stored_filename
file_path
```

are intentionally not exposed.

Uses Pydantic v2:

```python
ConfigDict(from_attributes=True)
```

---

# REPORT SERVICE — IMPLEMENTED

File:

```text
backend/app/services/report_service.py
```

Current responsibilities:

```text
Receive UploadFile
    ↓
Create uploads directory
    ↓
Generate UUID filename
    ↓
Save binary file
    ↓
Create Report ORM object
    ↓
Commit database transaction
    ↓
Refresh object
    ↓
Return Report
```

Files are currently stored locally under:

```text
backend/uploads/
```

---

# REPORT UPLOAD API — IMPLEMENTED

File:

```text
backend/app/api/routes/report.py
```

Endpoint:

```text
POST /api/reports/upload
```

Authentication is required.

The authenticated user's ID is used.

The client must NOT supply a user ID.

Allowed file types:

```text
.pdf
.png
.jpg
.jpeg
```

Successful response:

```text
201 Created
```

---

# IMMEDIATE NEXT ACTION

Before doing OCR, verify the report upload end-to-end.

Start backend:

```powershell
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Authorize with JWT.

Test:

```text
POST /api/reports/upload
```

Upload a small PDF or image.

Verify:

1. Swagger returns `201 Created`.
2. PostgreSQL contains the report row.
3. `backend/uploads/` contains the generated file.

Do not assume upload works until it has been tested.

---

# NEXT FEATURE — OCR

After successful upload verification, build OCR using EasyOCR.

Target architecture:

```text
Stored Report
    ↓
OCR Service
    ↓
EasyOCR
    ↓
Extracted Text
    ↓
OCR Result Model
    ↓
PostgreSQL
```

Build OCR incrementally.

Do not implement the entire OCR pipeline in one giant change.

---

# FUTURE

After OCR:

```text
OCR
 ↓
Gemini
 ↓
Structured Medical Analysis
 ↓
Dashboard
 ↓
Embeddings
 ↓
FAISS
 ↓
RAG
 ↓
Chat With Report
```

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
