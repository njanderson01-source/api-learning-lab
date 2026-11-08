"""Application settings loaded from environment / .env file."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root is two levels above app/ (…/api-learning-lab)
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """Runtime config. Secrets stay on the server — never in the browser."""

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE) if _ENV_FILE.is_file() else ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    freellmapi_base_url: str = "http://localhost:3001/v1"
    # Exact env name: FREELLMAPI_API_KEY
    freellmapi_api_key: str = ""
    freellmapi_model: str = "auto"
    host: str = "127.0.0.1"
    port: int = 8000
    # Short timeout so beginners get a clear error instead of a hanging UI
    llm_timeout_seconds: float = 25.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
