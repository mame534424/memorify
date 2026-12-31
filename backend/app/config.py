"""Application configuration, loaded from the environment.

Every setting comes from an environment variable (or a ``.env`` file at the
repository root). Missing configuration fails fast at import time instead of
surfacing later as a confusing database error.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven settings for the backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PROJECT_NAME: str = "memorify"
    VERSION: str = "0.1.0"

    # Sync SQLAlchemy URL, e.g.
    # postgresql://postgres:password@db.<project>.supabase.co:5432/postgres
    DATABASE_URL: str


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings instance."""
    return Settings()
