import os

POSTGRES_USER = os.getenv("POSTGRES_USER", "procurement")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "Procure2026!")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "procurement_db")
APP_SECRET = os.getenv("APP_SECRET", "dev-secret")
USE_SQLITE = os.getenv("USE_SQLITE", "false").lower() == "true"

if USE_SQLITE:
    DATABASE_URL = "sqlite+aiosqlite:///./procurement.db"
else:
    DATABASE_URL = (
        f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
        f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )
