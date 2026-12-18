"""Application settings loaded from environment / .env file."""

from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root is two levels above app/ (…/api-learning-lab)
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _PROJECT_ROOT / ".env"

SUPPORTED_PROVIDERS = ("freellmapi", "openrouter", "nanogpt")

# Accept a few beginner spellings, then store the canonical name.
_PROVIDER_ALIASES = {
    "freellmapi": "freellmapi",
    "free-llm-api": "freellmapi",
    "free_llm_api": "freellmapi",
    "openrouter": "openrouter",
    "open-router": "openrouter",
    "nanogpt": "nanogpt",
    "nano-gpt": "nanogpt",
    "nano_gpt": "nanogpt",
}

_PROVIDER_DEFAULT_MODELS = {
    "freellmapi": "auto",
    "openrouter": "openrouter/free",
    "nanogpt": "z-ai/glm-5.3",
}


class ResolvedLLM(NamedTuple):
    """The provider, URL, key, and model the backend will actually call."""

    provider: str
    display_name: str
    base_url: str
    api_key: str
    model: str
    key_env_name: str
    base_url_env_name: str
    model_env_name: str

    def __repr__(self) -> str:
        # Never print the raw key if this object is logged or shown in a traceback.
        masked = "***" if self.api_key else ""
        return (
            "ResolvedLLM("
            f"provider={self.provider!r}, "
            f"display_name={self.display_name!r}, "
            f"base_url={self.base_url!r}, "
            f"api_key={masked!r}, "
            f"model={self.model!r}, "
            f"key_env_name={self.key_env_name!r}, "
            f"base_url_env_name={self.base_url_env_name!r}, "
            f"model_env_name={self.model_env_name!r})"
        )


class Settings(BaseSettings):
    """Runtime config. Secrets stay on the server — never in the browser."""

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE) if _ENV_FILE.is_file() else ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Choose one: freellmapi | openrouter | nanogpt
    # Default stays local so existing FreeLLMAPI testing still works.
    llm_provider: str = "freellmapi"

    freellmapi_base_url: str = "http://localhost:3001/v1"
    # Exact env name: FREELLMAPI_API_KEY
    freellmapi_api_key: str = ""
    freellmapi_model: str = "auto"

    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    # Exact env name: OPENROUTER_API_KEY
    openrouter_api_key: str = ""
    openrouter_model: str = "openrouter/free"
    # Optional OpenRouter attribution headers (ignored by other providers)
    openrouter_http_referer: str = "http://127.0.0.1:8000"
    openrouter_app_title: str = "API Learning Lab"

    nanogpt_base_url: str = "https://api.nano-gpt.com/api/v1"
    # Exact env name: NANOGPT_API_KEY
    nanogpt_api_key: str = ""
    # Included in NanoGPT Pro. Switch with NANOGPT_MODEL=deepseek/deepseek-v4.1-flash
    nanogpt_model: str = "z-ai/glm-5.3"

    host: str = "127.0.0.1"
    port: int = 8000
    # Short timeout so beginners get a clear error instead of a hanging UI
    llm_timeout_seconds: float = 25.0


def normalize_provider(raw: str) -> str:
    """Return a canonical provider name, or the cleaned unknown value."""
    # Empty and whitespace-only values both mean "use the local default".
    key = (raw or "").strip().lower().replace(" ", "")
    if not key:
        return "freellmapi"
    return _PROVIDER_ALIASES.get(key, key)


def resolve_llm(settings: Settings) -> ResolvedLLM:
    """Pick the active provider settings from LLM_PROVIDER."""
    provider = normalize_provider(settings.llm_provider)
    if provider == "freellmapi":
        return ResolvedLLM(
            provider="freellmapi",
            display_name="FreeLLMAPI",
            base_url=(settings.freellmapi_base_url or "").strip()
            or "http://localhost:3001/v1",
            api_key=settings.freellmapi_api_key or "",
            model=(settings.freellmapi_model or "").strip()
            or _PROVIDER_DEFAULT_MODELS["freellmapi"],
            key_env_name="FREELLMAPI_API_KEY",
            base_url_env_name="FREELLMAPI_BASE_URL",
            model_env_name="FREELLMAPI_MODEL",
        )
    if provider == "openrouter":
        return ResolvedLLM(
            provider="openrouter",
            display_name="OpenRouter",
            base_url=(settings.openrouter_base_url or "").strip()
            or "https://openrouter.ai/api/v1",
            api_key=settings.openrouter_api_key or "",
            model=(settings.openrouter_model or "").strip()
            or _PROVIDER_DEFAULT_MODELS["openrouter"],
            key_env_name="OPENROUTER_API_KEY",
            base_url_env_name="OPENROUTER_BASE_URL",
            model_env_name="OPENROUTER_MODEL",
        )
    if provider == "nanogpt":
        return ResolvedLLM(
            provider="nanogpt",
            display_name="NanoGPT",
            base_url=(settings.nanogpt_base_url or "").strip()
            or "https://api.nano-gpt.com/api/v1",
            api_key=settings.nanogpt_api_key or "",
            model=(settings.nanogpt_model or "").strip()
            or _PROVIDER_DEFAULT_MODELS["nanogpt"],
            key_env_name="NANOGPT_API_KEY",
            base_url_env_name="NANOGPT_BASE_URL",
            model_env_name="NANOGPT_MODEL",
        )
    supported = ", ".join(SUPPORTED_PROVIDERS)
    raise ValueError(
        f"Unknown LLM_PROVIDER '{settings.llm_provider}'. "
        f"Set LLM_PROVIDER to one of: {supported}."
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
