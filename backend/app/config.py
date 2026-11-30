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

    # Any OpenAI-compatible provider works (OpenRouter default; APInex / local routers OK)
    llm_base_url: str = "https://openrouter.ai/api/v1"
    # Exact env name: LLM_API_KEY
    llm_api_key: str = ""
    llm_model: str = "openrouter/free"
    # Optional OpenRouter attribution headers (ignored by other providers)
    openrouter_http_referer: str = "http://127.0.0.1:8000"
    openrouter_app_title: str = "API Learning Lab"
    host: str = "127.0.0.1"
    port: int = 8000
    # Short timeout so beginners get a clear error instead of a hanging UI
    llm_timeout_seconds: float = 25.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
