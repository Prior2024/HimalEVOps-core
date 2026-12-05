from app.auth.database import engine
from sqlalchemy import text

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        print("✅ Successfully connected to Neon!")
        print("Database version:", result.fetchone()[0])
except Exception as e:
    print("❌ Connection failed:", e)