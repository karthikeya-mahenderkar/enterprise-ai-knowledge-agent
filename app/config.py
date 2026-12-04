from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"

    raw_docs_path: Path = Path("data/raw_docs")
    processed_data_path: Path = Path("data/processed")
    sqlite_db_path: Path = Path("storage/sqlite/customer_voice.db")
    chroma_path: Path = Path("storage/chroma")

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    use_gemini: bool = True
    gemini_api_key: str | None = Field(default=None, repr=False)
    gemini_model: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def gemini_ready(self) -> bool:
        return bool(self.use_gemini and self.gemini_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
