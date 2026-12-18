"""Shared fixtures. LLM providers are always mocked — never call a real API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app


@pytest.fixture(autouse=True)
def _clear_settings_cache():
    """Drop cached Settings before and after every test."""
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def settings_with_key(monkeypatch: pytest.MonkeyPatch) -> Settings:
    get_settings.cache_clear()
    monkeypatch.setenv("LLM_PROVIDER", "freellmapi")
    monkeypatch.setenv("FREELLMAPI_API_KEY", "test-key-not-real")
    monkeypatch.setenv("FREELLMAPI_BASE_URL", "http://localhost:3001/v1")
    monkeypatch.setenv("FREELLMAPI_MODEL", "auto")
    get_settings.cache_clear()
    return get_settings()


@pytest.fixture
def settings_missing_key(monkeypatch: pytest.MonkeyPatch) -> Settings:
    get_settings.cache_clear()
    monkeypatch.setenv("LLM_PROVIDER", "freellmapi")
    monkeypatch.setenv(
        "FREELLMAPI_API_KEY", "freellmapi-replace-with-your-real-local-key"
    )
    monkeypatch.setenv("FREELLMAPI_BASE_URL", "http://localhost:3001/v1")
    get_settings.cache_clear()
    return get_settings()


@pytest.fixture
def settings_nanogpt(monkeypatch: pytest.MonkeyPatch) -> Settings:
    get_settings.cache_clear()
    monkeypatch.setenv("LLM_PROVIDER", "nanogpt")
    monkeypatch.setenv("NANOGPT_API_KEY", "test-nanogpt-key-not-real")
    monkeypatch.setenv("NANOGPT_BASE_URL", "https://api.nano-gpt.com/api/v1")
    monkeypatch.setenv("NANOGPT_MODEL", "z-ai/glm-5.3")
    get_settings.cache_clear()
    return get_settings()


@pytest.fixture
def client() -> TestClient:
    get_settings.cache_clear()
    with TestClient(app) as c:
        yield c
    get_settings.cache_clear()
