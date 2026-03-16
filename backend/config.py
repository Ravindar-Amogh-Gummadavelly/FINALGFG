"""Centralized configuration from environment variables."""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings loaded from environment."""

    # API Keys
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    GOOGLE_API_KEY_CHAT: str = os.getenv("GOOGLE_API_KEY_CHAT", "") or os.getenv("GOOGLE_API_KEY", "")

    # Database
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "data", "insightflow.db"))

    # Server
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8001"))
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # LLM Settings
    SQL_MODEL: str = os.getenv("SQL_MODEL", "gemini-flash-lite-latest")
    INSIGHT_MODEL: str = os.getenv("INSIGHT_MODEL", "gemini-flash-lite-latest")
    SQL_TEMPERATURE: float = 0.0
    INSIGHT_TEMPERATURE: float = 0.7
    SQL_MAX_TOKENS: int = 500
    INSIGHT_MAX_TOKENS: int = 300

    # Query Safety
    QUERY_TIMEOUT_SECONDS: int = 30
    MAX_RESULT_ROWS: int = 10000

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]


settings = Settings()
