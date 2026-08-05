from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql+psycopg://postgres:ayush123@localhost:5432/medisense_db"

try:
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT current_database(), current_user"))
        print(result.fetchone())

    print("✅ Database connection successful!")

except Exception as e:
    print("❌ Error:")
    print(type(e).__name__)
    print(e)