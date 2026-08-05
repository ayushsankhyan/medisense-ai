from fastapi import FastAPI
from sqlalchemy import text

from app.database.database import engine, Base

# Import models so SQLAlchemy registers them
from app.models.user import User

# Import routers
from app.api.routes.auth import router as auth_router

app = FastAPI(
    title="MediSense AI",
    version="1.0.0"
)

# Register all API routes
app.include_router(auth_router)

# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "Database Connected Successfully"
    }