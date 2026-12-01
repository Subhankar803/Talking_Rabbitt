"""
config.py
Central configuration for Talking Rabbitt.
All environment-dependent values are loaded here so no other module
reads os.environ directly.
"""
import os
from pathlib import Path
from urllib.parse import quote_plus
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _build_database_url() -> tuple[str, str, str, str, str, str]:
    """Resolve DATABASE_URL / Railway Postgres or MySQL URLs and ensure driver scheme."""
    raw_url = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or os.getenv("POSTGRESQL_URL")
        or os.getenv("MYSQL_URL")
        or os.getenv("MYSQL_PUBLIC_URL")
        or ""
    ).strip()

    # Detect whether Railway PostgreSQL or MySQL individual vars are provided
    if os.getenv("PGHOST") and not os.getenv("DB_HOST"):
        driver = "postgresql+psycopg2"
        db_host = os.getenv("PGHOST", "localhost")
        db_port = os.getenv("PGPORT", "5432")
        db_user = os.getenv("PGUSER", "postgres")
        db_password = os.getenv("PGPASSWORD", "")
        db_name = os.getenv("PGDATABASE", "railway")
    else:
        driver = "mysql+pymysql"
        db_host = os.getenv("DB_HOST") or os.getenv("MYSQLHOST") or "localhost"
        db_port = os.getenv("DB_PORT") or os.getenv("MYSQLPORT") or "3306"
        db_user = os.getenv("DB_USER") or os.getenv("MYSQLUSER") or "root"
        db_password = os.getenv("DB_PASSWORD") or os.getenv("MYSQLPASSWORD") or ""
        db_name = os.getenv("DB_NAME") or os.getenv("MYSQLDATABASE") or "talking_rabbitt"

    if raw_url:
        if raw_url.startswith("postgres://"):
            url = "postgresql+psycopg2://" + raw_url[len("postgres://"):]
        elif raw_url.startswith("postgresql://"):
            url = "postgresql+psycopg2://" + raw_url[len("postgresql://"):]
        elif raw_url.startswith("mysql://"):
            url = "mysql+pymysql://" + raw_url[len("mysql://"):]
        elif raw_url.startswith("mysql2://"):
            url = "mysql+pymysql://" + raw_url[len("mysql2://"):]
        else:
            url = raw_url
        return url, db_host, db_port, db_user, db_password, db_name

    encoded_user = quote_plus(db_user)
    encoded_password = quote_plus(db_password)
    url = f"{driver}://{encoded_user}:{encoded_password}@{db_host}:{db_port}/{db_name}"
    return url, db_host, db_port, db_user, db_password, db_name


def _parse_allowed_origins() -> list[str]:
    raw = os.getenv("ALLOWED_ORIGINS", "*").strip()
    if not raw or raw == "*":
        return ["*"]
    return [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]


_DB_URL, _DB_HOST, _DB_PORT, _DB_USER, _DB_PASSWORD, _DB_NAME = _build_database_url()


class Settings:
    # --- Database ---
    DB_HOST = _DB_HOST
    DB_PORT = _DB_PORT
    DB_USER = _DB_USER
    DB_PASSWORD = _DB_PASSWORD
    DB_NAME = _DB_NAME

    # Full SQLAlchemy connection string (PostgreSQL or MySQL)
    DATABASE_URL = _DB_URL

    # --- LLM ---
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
    GROK_API_KEY = os.getenv("GROK_API_KEY", "").strip()
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
    LLM_MODEL = os.getenv("LLM_MODEL", "claude-sonnet-4-6").strip()

    # --- Storage ---
    STORAGE_DIR = Path(os.getenv("STORAGE_DIR", str(BASE_DIR / "storage")))
    UPLOAD_DIR = STORAGE_DIR / "uploads"
    CACHE_DIR = STORAGE_DIR / "cache"
    MAX_UPLOAD_MB = 25

    # --- App ---
    APP_NAME = "Talking Rabbitt"
    DEBUG = os.getenv("DEBUG", "true").lower() == "true"
    ALLOWED_ORIGINS = _parse_allowed_origins()


settings = Settings()

settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.CACHE_DIR.mkdir(parents=True, exist_ok=True)
