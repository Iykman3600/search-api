from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Each field is read from the environment variable of the same name, e.g. DATABASE_URL."""

    database_url: str


@lru_cache
def get_settings() -> Settings:
    """Settings, read once from the environment."""
    return Settings()
