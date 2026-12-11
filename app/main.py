from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import settings
from app.database.database import engine

# Import routers
from app.api.routes.auth import router as auth_router
from app.api.routes.report import router as report_router
from app.api.routes.ocr import router as ocr_router
from app.api.routes.analysis import router as analysis_router
from app.api.routes.report_history import router as report_history_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.chat import router as chat_router

if not settings.SECRET_KEY:
    raise RuntimeError("Set SECRET_KEY in the environment or a local .env file.")

app = FastAPI(
    title="MediSense AI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(auth_router)
app.include_router(report_router)
app.include_router(ocr_router)
app.include_router(analysis_router)
app.include_router(report_history_router)
app.include_router(dashboard_router)
app.include_router(chat_router)


@app.get("/health/live", tags=["health"])
def live_health():
    return {"status": "ok"}


@app.get("/health/ready", tags=["health"])
def ready_health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.get("/")
def home():
    return ready_health()
