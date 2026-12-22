from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Each field is read from the environment variable of the same name, e.g. MIN_SIMILARITY."""

    database_url: str
    min_similarity: float = 0.5
    max_results: int = 10

    max_sources: int = 5  # chunks given to the language model
    llm_base_url: str = "http://localhost:11434/v1"
    llm_model: str = "llama3.2:3b"
    llm_timeout_seconds: float = 60
    llm_api_key: SecretStr | None = None


@lru_cache
def get_settings() -> Settings:
    """Settings, read once from the environment."""
    return Settings()
