from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Each field is read from the environment variable of the same name, e.g. MIN_SIMILARITY."""

    database_url: str
    min_similarity: float = 0.5
    max_results: int = 10


@lru_cache
def get_settings() -> Settings:
    """Settings, read once from the environment."""
    return Settings()
