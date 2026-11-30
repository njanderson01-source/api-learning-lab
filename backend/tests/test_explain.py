"""Explain endpoint tests — LLM provider is mocked; never contact OpenRouter."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from openai import APIConnectionError, APITimeoutError, RateLimitError

from app.llm import LLMError, explain as llm_explain


def _fake_completion(text: str = "A clear beginner answer."):
    message = SimpleNamespace(content=text)
    choice = SimpleNamespace(message=message)
    return SimpleNamespace(choices=[choice], model="some-upstream-ignored")


def test_explain_success(client, monkeypatch, settings_with_key):
    fake_client = MagicMock()
    fake_client.chat.completions.create.return_value = _fake_completion(
        "An API endpoint is a specific URL where a server accepts requests."
    )

    def fake_explain(question):
        return llm_explain(question, client=fake_client, settings=settings_with_key)

    monkeypatch.setattr("app.routes.explain.explain", fake_explain)

    response = client.post(
        "/api/explain",
        json={"question": "What is an API endpoint?"},
    )
    assert response.status_code == 200
    data = response.json()
    assert set(data.keys()) == {"answer", "model_requested"}
    assert "API endpoint" in data["answer"]
    assert data["model_requested"] == "openrouter/free"
    fake_client.chat.completions.create.assert_called_once()


def test_explain_missing_question_field(client):
    response = client.post("/api/explain", json={})
    assert response.status_code == 422


def test_explain_blank_question(client):
    response = client.post("/api/explain", json={"question": "   "})
    assert response.status_code == 422
    body = response.json()
    # Pydantic/FastAPI validation detail should be present and beginner-friendly
    assert "detail" in body


def test_explain_too_long_question(client):
    response = client.post("/api/explain", json={"question": "x" * 2001})
    assert response.status_code == 422


def test_explain_missing_key(client, monkeypatch, settings_missing_key):
    def fake_explain(question):
        raise LLMError(
            "AI is not configured yet. On the server, copy .env.example to .env "
            "and set LLM_API_KEY to your OpenRouter key from https://openrouter.ai/keys.",
            status_code=503,
            category="missing_config",
        )

    monkeypatch.setattr("app.routes.explain.explain", fake_explain)

    response = client.post(
        "/api/explain",
        json={"question": "What is a variable?"},
    )
    assert response.status_code == 503
    detail = response.json()["detail"]
    error_text = detail.get("error") if isinstance(detail, dict) else str(detail)
    assert "LLM_API_KEY" in error_text or "configured" in error_text.lower()
    # Never leak key material
    assert "test-key" not in error_text
    assert "sk-" not in error_text


def test_explain_connection_failure(client, monkeypatch, settings_with_key):
    def fake_explain(question):
        raise LLMError(
            "Could not reach the LLM provider. Check your internet connection and that "
            "LLM_BASE_URL is correct (OpenRouter default: https://openrouter.ai/api/v1).",
            status_code=503,
            category="router_unavailable",
        )

    monkeypatch.setattr("app.routes.explain.explain", fake_explain)

    response = client.post(
        "/api/explain",
        json={"question": "What does JSON look like?"},
    )
    assert response.status_code == 503
    detail = response.json()["detail"]
    error_text = detail.get("error") if isinstance(detail, dict) else str(detail)
    assert "reach" in error_text.lower() or "provider" in error_text.lower()


def test_llm_build_client_rejects_placeholder_key(settings_missing_key):
    from app.llm import build_client

    with pytest.raises(LLMError) as exc_info:
        build_client(settings_missing_key)
    assert exc_info.value.status_code == 503
    assert exc_info.value.category == "missing_config"


def test_llm_explain_connection_error_maps_cleanly(settings_with_key):
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = APIConnectionError(
        request=MagicMock()
    )

    with pytest.raises(LLMError) as exc_info:
        llm_explain("Explain lists", client=fake_client, settings=settings_with_key)
    assert exc_info.value.status_code == 503
    assert exc_info.value.category == "router_unavailable"


def test_llm_explain_timeout_maps_cleanly(settings_with_key):
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = APITimeoutError(request=MagicMock())

    with pytest.raises(LLMError) as exc_info:
        llm_explain("Explain GET", client=fake_client, settings=settings_with_key)
    assert exc_info.value.status_code == 504
    assert exc_info.value.category == "timeout"


def test_llm_explain_rate_limit_maps_cleanly(settings_with_key):
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = RateLimitError(
        message="rate limited",
        response=MagicMock(status_code=429, headers={}),
        body=None,
    )

    with pytest.raises(LLMError) as exc_info:
        llm_explain("Explain POST", client=fake_client, settings=settings_with_key)
    assert exc_info.value.status_code == 429
    assert exc_info.value.category == "rate_limit"
