"""Settings from environment variables (and a local `.env`, never committed)."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Embeddings (Voyage AI). The 4-series models are multilingual (ES + EN).
    voyage_api_key: SecretStr | None = None
    embedding_model: str = "voyage-4-large"
    embedding_dimension: int = 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
