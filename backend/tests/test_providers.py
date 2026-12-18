"""Provider selection tests. No real network calls."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.config import get_settings, resolve_llm
from app.llm import LLMError, build_client, explain as llm_explain


def _settings(monkeypatch: pytest.MonkeyPatch, **env: str):
    get_settings.cache_clear()
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    get_settings.cache_clear()
    return get_settings()


def test_default_provider_keeps_local_freellmapi(monkeypatch: pytest.MonkeyPatch):
    settings = _settings(
        monkeypatch,
        LLM_PROVIDER="freellmapi",
        FREELLMAPI_API_KEY="test-key-not-real",
        FREELLMAPI_BASE_URL="http://localhost:3001/v1",
        FREELLMAPI_MODEL="auto",
    )
    active = resolve_llm(settings)
    assert active.provider == "freellmapi"
    assert active.base_url == "http://localhost:3001/v1"
    assert active.model == "auto"
    assert active.key_env_name == "FREELLMAPI_API_KEY"
    assert "test-key-not-real" not in repr(active)
    assert "api_key='***'" in repr(active)


def test_blank_provider_falls_back_to_freellmapi(monkeypatch: pytest.MonkeyPatch):
    for blank in ("", "   ", "\t"):
        settings = _settings(
            monkeypatch,
            LLM_PROVIDER=blank,
            FREELLMAPI_API_KEY="test-key-not-real",
        )
        active = resolve_llm(settings)
        assert active.provider == "freellmapi"
        assert active.base_url == "http://localhost:3001/v1"


def test_nanogpt_defaults(monkeypatch: pytest.MonkeyPatch):
    settings = _settings(
        monkeypatch,
        LLM_PROVIDER="nanogpt",
        NANOGPT_API_KEY="test-nanogpt-key-not-real",
    )
    active = resolve_llm(settings)
    assert active.provider == "nanogpt"
    assert active.base_url == "https://api.nano-gpt.com/api/v1"
    assert active.model == "z-ai/glm-5.3"
    assert active.key_env_name == "NANOGPT_API_KEY"


def test_nanogpt_model_switch(monkeypatch: pytest.MonkeyPatch):
    settings = _settings(
        monkeypatch,
        LLM_PROVIDER="nano-gpt",
        NANOGPT_API_KEY="test-nanogpt-key-not-real",
        NANOGPT_MODEL="deepseek/deepseek-v4.1-flash",
    )
    active = resolve_llm(settings)
    assert active.provider == "nanogpt"
    assert active.model == "deepseek/deepseek-v4.1-flash"


def test_openrouter_defaults(monkeypatch: pytest.MonkeyPatch):
    settings = _settings(
        monkeypatch,
        LLM_PROVIDER="openrouter",
        OPENROUTER_API_KEY="test-openrouter-key-not-real",
    )
    active = resolve_llm(settings)
    assert active.provider == "openrouter"
    assert active.base_url == "https://openrouter.ai/api/v1"
    assert active.model == "openrouter/free"
    assert active.key_env_name == "OPENROUTER_API_KEY"


def test_unknown_provider_is_rejected(monkeypatch: pytest.MonkeyPatch):
    settings = _settings(monkeypatch, LLM_PROVIDER="not-a-provider")
    with pytest.raises(LLMError) as exc_info:
        build_client(settings)
    assert exc_info.value.status_code == 503
    assert "LLM_PROVIDER" in exc_info.value.message
    assert "nanogpt" in exc_info.value.message


def test_nanogpt_placeholder_key_names_env_var(monkeypatch: pytest.MonkeyPatch):
    settings = _settings(
        monkeypatch,
        LLM_PROVIDER="nanogpt",
        NANOGPT_API_KEY="nanogpt-replace-with-your-real-key",
    )
    with pytest.raises(LLMError) as exc_info:
        build_client(settings)
    assert exc_info.value.status_code == 503
    assert "NANOGPT_API_KEY" in exc_info.value.message
    assert "nanogpt-replace-with-your-real-key" not in exc_info.value.message


def test_nanogpt_explain_uses_selected_model(settings_nanogpt):
    fake_client = MagicMock()
    message = SimpleNamespace(content="A short beginner answer.")
    fake_client.chat.completions.create.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=message)]
    )

    answer, model_requested = llm_explain(
        "What is an API?",
        client=fake_client,
        settings=settings_nanogpt,
    )
    assert answer == "A short beginner answer."
    assert model_requested == "z-ai/glm-5.3"
    fake_client.chat.completions.create.assert_called_once()
    kwargs = fake_client.chat.completions.create.call_args.kwargs
    assert kwargs["model"] == "z-ai/glm-5.3"


def test_build_client_uses_nanogpt_base_url(settings_nanogpt):
    client = build_client(settings_nanogpt)
    assert "api.nano-gpt.com/api/v1" in str(client.base_url)
