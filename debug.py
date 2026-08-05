from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql+psycopg://postgres:ayush123@localhost:5432/medisense_db"
)

with engine.connect() as conn:
    print("Current database:")
    print(conn.execute(text("SELECT current_database()")).fetchone())

    print("\nCurrent schema:")
    print(conn.execute(text("SELECT current_schema()")).fetchone())

    print("\nTables:")
    tables = conn.execute(text("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema='public'
    """))

    for table in tables:
        print(table)