"""Application configuration loaded from environment variables."""

from functools import lru_cache
import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    app_name = "Self-RAG API"
    api_prefix = "/api/v1"
    environment = os.getenv("ENVIRONMENT", "development")
    cors_origins = tuple(
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
        if origin.strip()
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
