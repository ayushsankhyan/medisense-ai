# MediSense AI

MediSense AI is a FastAPI prototype for authenticated report intake. Users can register, sign in, and upload a PDF or supported image. The service stores the file on local disk and records ownership and metadata in PostgreSQL.

## Run locally

From the repository root, create and activate a virtual environment. On macOS or Linux, use `source .venv/bin/activate`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Create the PostgreSQL database and set DATABASE_URL and SECRET_KEY in .env.
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

## Try it

1. Create a local PostgreSQL database named `medisense_db`, or use an existing development database dedicated to the project. Set `DATABASE_URL` in `.env` with the `postgresql+psycopg://` scheme. Generate a local signing secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"` and set `SECRET_KEY`.
2. After starting the service, open [Swagger UI](http://127.0.0.1:8000/docs).
3. Call `POST /api/auth/register` with `full_name`, `email`, and `password`.
4. Use **Authorize** or call `POST /api/auth/login` with the email in the form's `username` field. The login returns a JWT bearer token.
5. Call `GET /api/auth/me` to verify the session. Upload a synthetic file as multipart field `file` to `POST /api/reports/upload`. A successful upload returns HTTP 201 and report metadata.

`GET /` verifies the PostgreSQL connection. The migration in this repo initializes an empty database. If you previously created tables with local-only migrations, compare that schema with the checked-in baseline before bringing the database onto this migration history.

## Repository layout

```text
app/api/routes/             Authentication and report upload endpoints
app/core/                   Environment configuration and auth dependencies
app/database/               SQLAlchemy engine and session lifecycle
app/models/                 User and report tables
app/schemas/                Request and response schemas
app/services/               Authentication and report storage
alembic/versions/           Initial database schema
docs/                       Historical development and handoff notes
.env.example                Local configuration template
```

## Scope and limitations

This milestone covers authentication, upload, and metadata. OCR, extraction, interpretation, and clinical validation are outside the implemented pipeline. Use synthetic documents for demos. The app stores uploads locally and checks the filename extension.

Built by [Ayush Sankhyan](https://github.com/ayushsankhyan).
