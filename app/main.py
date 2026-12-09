from fastapi import FastAPI
from sqlalchemy import text

from app.core.config import settings
from app.database.database import engine

# Import routers
from app.api.routes.auth import router as auth_router
from app.api.routes.report import router as report_router

if not settings.SECRET_KEY:
    raise RuntimeError("Set SECRET_KEY in the environment or a local .env file.")

app = FastAPI(
    title="MediSense AI",
    version="1.0.0"
)

# Register API routes
app.include_router(auth_router)
app.include_router(report_router)


@app.get("/")
def home():

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "Database Connected Successfully"
    }
