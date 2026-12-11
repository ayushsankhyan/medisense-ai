# MediSense AI — Project Handoff

## 1. Project

MediSense AI is an AI-powered medical report analysis platform.

Long-term vision:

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
Extracted Text
 ↓
Google Gemini
 ↓
Medical Explanation
 ↓
Risk Detection
 ↓
Recommendations
 ↓
Embeddings
 ↓
Vector Search
 ↓
RAG
 ↓
Chat With Report
```

Developer: Ayush Sharma

This is a portfolio project intended to demonstrate backend and AI engineering skills.

---

# 2. Technology Stack

## Backend

* Python
* FastAPI
* PostgreSQL
* SQLAlchemy ORM
* Pydantic v2
* Alembic
* JWT Authentication
* OAuth2PasswordBearer
* Passlib
* bcrypt
* psycopg3
* Uvicorn

## AI

* EasyOCR
* Google Gemini
* FAISS
* Torch

Future:

* Embeddings
* Vector Search
* RAG
* Conversation Memory

---

# 3. GitHub

Repository:

```text
https://github.com/ayushsankhyan/medisense-ai
```

Repository already exists.

Do not create another repository.

Git remote is already configured.

Main branch:

```text
main
```

---

# 4. Development Tools

* VS Code
* PowerShell
* PostgreSQL
* pgAdmin
* FastAPI Swagger/OpenAPI
* Git
* GitHub
* Claude Code

Swagger:

```text
http://127.0.0.1:8000/docs
```

Run backend:

```powershell
uvicorn app.main:app --reload
```

---

# 5. Project Structure

```text
medisense-ai/
│
├── CLAUDE.md
├── PROJECT_HANDOFF.md
├── CURRENT_STATE.md
│
└── backend/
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
    ├── uploads/
    ├── tests/
    ├── alembic.ini
    ├── requirements.txt
    ├── .env
    └── .gitignore
```

---

# 6. Authentication — COMPLETE

Implemented:

```text
POST /api/auth/register
POST /api/auth/login
GET /api/auth/me
```

JWT works.

OAuth2 works.

Swagger authorization works.

Password hashing works.

Do not rebuild authentication.

---

# 7. Database — COMPLETE

PostgreSQL:

```text
medisense_db
```

SQLAlchemy works.

`.env` supplies configuration.

---

# 8. Alembic — COMPLETE

Alembic is configured.

Do not use:

```python
Base.metadata.create_all()
```

for schema management.

Use:

```powershell
alembic revision --autogenerate -m "description"
```

then review and:

```powershell
alembic upgrade head
```

---

# 9. Database Tables

Current:

```text
users
reports
```

Future:

```text
ocr_results
ai_analysis
chat_history
```

---

# 10. Report Model — COMPLETE

File:

```text
backend/app/models/report.py
```

Fields:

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
User 1 → N Reports
```

---

# 11. Report Migration — COMPLETE

Migration:

```text
e1b03eb785a5_create_reports_table.py
```

Applied successfully.

`reports` table was verified in PostgreSQL.

---

# 12. Report Schema — COMPLETE

File:

```text
backend/app/schemas/report.py
```

Response:

```text
ReportResponse
```

Public fields:

```text
id
original_filename
file_type
status
uploaded_at
```

Internal storage information is hidden.

---

# 13. Report Service — COMPLETE

File:

```text
backend/app/services/report_service.py
```

Responsibilities:

```text
Receive file
 ↓
Generate UUID
 ↓
Save file
 ↓
Create Report record
 ↓
Commit
 ↓
Return report
```

Local storage:

```text
backend/uploads/
```

---

# 14. Upload API — IMPLEMENTED

Endpoint:

```text
POST /api/reports/upload
```

Authentication required.

Allowed:

```text
PDF
PNG
JPG
JPEG
```

Returns:

```text
201 Created
```

---

# 15. CURRENT CHECKPOINT

The upload API has been implemented.

The actual end-to-end upload still needs to be verified.

Test through Swagger.

Then verify:

```text
Swagger
+
PostgreSQL
+
uploads/
```

Do not move to OCR until this succeeds.

---

# 16. Next Feature — OCR

Use EasyOCR.

Target:

```text
Report
 ↓
Stored File
 ↓
OCR Service
 ↓
EasyOCR
 ↓
Extracted Text
 ↓
ocr_results
 ↓
PostgreSQL
```

Build incrementally.

---

# 17. Future AI

After OCR:

```text
OCR Text
 ↓
Gemini
 ↓
Structured Analysis
 ↓
Dashboard
```

Then:

```text
OCR Text
 ↓
Chunking
 ↓
Embeddings
 ↓
FAISS
 ↓
Retrieval
 ↓
Gemini
 ↓
RAG Chat
```

---

# 18. Important Rules

Do not:

* Rebuild authentication.
* Reinitialize Git.
* Create another GitHub repository.
* Commit `.env`.
* Commit medical documents.
* Delete Alembic migrations.
* Reintroduce `create_all()`.

Maintain:

```text
Route
 ↓
Service
 ↓
Model
 ↓
Database
```

Teach each new concept before implementing it.

The current repository source code takes precedence if it differs from this handoff.
