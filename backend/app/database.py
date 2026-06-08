# app/database.py — YugabyteDB connection using SQLAlchemy
# YugabyteDB is PostgreSQL-compatible; use postgresql+psycopg2 dialect

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# ── Connection URL ─────────────────────────────────────────────
DATABASE_URL = (
    f"postgresql+psycopg2://{settings.DB_USER}:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
)

# ── Engine ─────────────────────────────────────────────────────
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,   # health-check before each checkout
    pool_size=10,
    max_overflow=20,
    echo=True,            #  CHANGED: shows every SQL query in terminal logs
                          #    Set back to False once everything is confirmed working
)

# ── Session factory ────────────────────────────────────────────
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=True,       #  CHANGED: was False — now flushes before each query
                          #    so writes are visible in YugabyteDB immediately
    bind=engine,
)

# ── Base class for ORM models ──────────────────────────────────
Base = declarative_base()


# ── FastAPI dependency ─────────────────────────────────────────
def get_db():
    """Yields a DB session per request; closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Startup connectivity test ──────────────────────────────────
def test_connection():
    """Verify YugabyteDB is reachable at startup."""
    try:
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version()")).fetchone()[0]
            print(f" YugabyteDB connected: {version[:60]}...")
            print(f"   Connected to: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
    except Exception as exc:
        print(f"YugabyteDB connection failed: {exc}")
        print(f"   Tried: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
        raise