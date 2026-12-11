import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")


class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL")
    if DATABASE_URL:
        if DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
        elif DATABASE_URL.startswith("postgresql://"):
            DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    GEMINI_EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
    FRONTEND_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            os.getenv("FRONTEND_ORIGIN", "http://localhost:5173"),
        ).split(",")
        if origin.strip()
    ]
    # Kept as a compatibility alias for existing local configuration.
    FRONTEND_ORIGIN = FRONTEND_ORIGINS[0] if FRONTEND_ORIGINS else "http://localhost:5173"
    UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads")))

    # "local" writes files to UPLOAD_DIR (development). "gcs" stores them in a
    # Google Cloud Storage bucket: Cloud Run containers have no persistent disk.
    STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local")
    GCS_BUCKET = os.getenv("GCS_BUCKET", "")
    # "easyocr" runs OCR inside this container; "gemini" asks Gemini to
    # transcribe scanned pages (useful where EasyOCR/PyTorch are not installed).
    OCR_ENGINE = os.getenv("OCR_ENGINE", "easyocr")
    MAX_UPLOAD_MB = float(os.getenv("MAX_UPLOAD_MB", "20"))
    # Emit anonymous usage events as structured logs (routed to BigQuery on GCP).
    ANALYTICS_ENABLED = os.getenv("ANALYTICS_ENABLED", "true").lower() == "true"

settings = Settings()
