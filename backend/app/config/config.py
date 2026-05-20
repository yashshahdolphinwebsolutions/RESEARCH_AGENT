import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


import urllib.parse

def _build_db_url() -> str:
    """Build PostgreSQL URL from individual DB_* environment variables."""
    host     = os.getenv("DB_HOST", "localhost")
    port     = os.getenv("DB_PORT", "5432")
    name     = os.getenv("DB_NAME", "research_agent_db")
    user     = urllib.parse.quote_plus(os.getenv("DB_USER", "postgres"))
    password = urllib.parse.quote_plus(os.getenv("DB_PASSWORD", ""))
    
    if password:
        return f"postgresql://{user}:{password}@{host}:{port}/{name}"
    return f"postgresql://{user}@{host}:{port}/{name}"


class BaseConfig:
    """Base configuration shared across all environments."""

    # ── Core ──────────────────────────────────────────────────────
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    DEBUG      = False
    TESTING    = False
    PORT       = int(os.getenv("PORT", 5000))

    # ── Database ──────────────────────────────────────────────────
    SQLALCHEMY_DATABASE_URI     = _build_db_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO             = False

    # ── JWT ───────────────────────────────────────────────────────
    JWT_SECRET_KEY          = os.getenv("JWT_SECRET_KEY", "jwt-dev-secret-key")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))
    )
    JWT_ALGORITHM = "HS256"

    # ── File Upload ───────────────────────────────────────────────
    UPLOAD_FOLDER       = os.getenv("UPLOAD_FOLDER", "./uploads")
    MAX_CONTENT_LENGTH  = int(os.getenv("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))  # 16 MB
    ALLOWED_EXTENSIONS  = set(os.getenv("ALLOWED_EXTENSIONS", "pdf,docx,txt").split(","))

    # ── LLM ───────────────────────────────────────────────────────
    LLM_PROVIDER       = os.getenv("LLM_PROVIDER", "google")   # google | nvidia

    # Google Gemini
    GOOGLE_API_KEY     = os.getenv("GOOGLE_API_KEY", "")
    GOOGLE_MODEL       = os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")

    # NVIDIA NIM
    NVIDIA_API_KEY     = os.getenv("NVIDIA_API_KEY", "")
    NVIDIA_BASE_URL    = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    NVIDIA_MODEL       = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct")

    # ── ChromaDB ──────────────────────────────────────────────────
    CHROMA_PERSIST_DIR      = os.getenv("CHROMA_PERSIST_DIR", "./chromadb/collections")
    CHROMA_COLLECTION_NAME  = os.getenv("CHROMA_COLLECTION_NAME", "DWS_Knowledge")

    # ── Redis / Celery ────────────────────────────────────────────
    REDIS_URL              = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_BROKER_URL      = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND  = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

    # ── Confidence Engine ─────────────────────────────────────────
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", 0.9))
    MAX_RETRY_COUNT      = int(os.getenv("MAX_RETRY_COUNT", 3))

    # ── CORS ──────────────────────────────────────────────────────
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


class DevelopmentConfig(BaseConfig):
    DEBUG           = True
    SQLALCHEMY_ECHO = True


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG   = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(BaseConfig):
    DEBUG           = False
    SQLALCHEMY_ECHO = False


config_map = {
    "development": DevelopmentConfig,
    "testing":     TestingConfig,
    "production":  ProductionConfig,
}


def get_config() -> BaseConfig:
    env = os.getenv("FLASK_ENV", "development")
    return config_map.get(env, DevelopmentConfig)
