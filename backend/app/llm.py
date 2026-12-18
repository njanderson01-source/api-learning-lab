"""OpenAI SDK wrapper for FreeLLMAPI, OpenRouter, or NanoGPT."""

from __future__ import annotations

import logging
import time
from typing import Optional

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from .config import ResolvedLLM, Settings, get_settings, resolve_llm

logger = logging.getLogger("api_learning_lab.llm")

SYSTEM_PROMPT = (
    "You are a patient, beginner-friendly tutor for someone learning Python and APIs. "
    "Use short sentences, plain language, and one concrete example when helpful. "
    "If you are unsure, say so clearly. "
    "Refuse harmful, illegal, or clearly off-topic requests (weapons, malware, adult content, "
    "or unrelated subjects) and briefly redirect the learner to Python/API topics."
)

# Placeholder values that mean "not configured yet"
_PLACEHOLDER_KEYS = frozenset(
    {
        "",
        "freellmapi-replace-me",
        "freellmapi-replace-with-your-real-local-key",
        "sk-or-replace-with-your-real-key",
        "nanogpt-replace-with-your-real-key",
    }
)


class LLMError(Exception):
    """Raised when the LLM call fails in a way the API should report to the client."""

    def __init__(self, message: str, status_code: int = 502, category: str = "upstream"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.category = category


def _active_llm(settings: Settings) -> ResolvedLLM:
    try:
        return resolve_llm(settings)
    except ValueError as exc:
        raise LLMError(str(exc), status_code=503, category="missing_config") from exc


def _default_headers(settings: Settings, active: ResolvedLLM) -> dict[str, str]:
    """OpenRouter reads these; other OpenAI-compatible APIs usually ignore them."""
    if active.provider != "openrouter":
        return {}
    headers: dict[str, str] = {}
    referer = (settings.openrouter_http_referer or "").strip()
    title = (settings.openrouter_app_title or "").strip()
    if referer:
        headers["HTTP-Referer"] = referer
    if title:
        headers["X-Title"] = title
    return headers


def _missing_key_message(active: ResolvedLLM) -> str:
    if active.provider == "freellmapi":
        return (
            "AI is not configured yet. On the server, copy .env.example to .env "
            "and set FREELLMAPI_API_KEY to your local FreeLLMAPI key."
        )
    if active.provider == "openrouter":
        return (
            "AI is not configured yet. On the server, copy .env.example to .env, "
            "set LLM_PROVIDER=openrouter, and set OPENROUTER_API_KEY to your "
            "OpenRouter key from https://openrouter.ai/keys."
        )
    if active.provider == "nanogpt":
        return (
            "AI is not configured yet. On the server, copy .env.example to .env, "
            "set LLM_PROVIDER=nanogpt, and set NANOGPT_API_KEY to your NanoGPT key "
            "from https://nano-gpt.com/api."
        )
    return (
        "AI is not configured yet. On the server, copy .env.example to .env "
        f"and set {active.key_env_name}."
    )


def build_client(settings: Optional[Settings] = None) -> OpenAI:
    settings = settings or get_settings()
    active = _active_llm(settings)
    key = (active.api_key or "").strip()
    if key in _PLACEHOLDER_KEYS:
        raise LLMError(
            _missing_key_message(active),
            status_code=503,
            category="missing_config",
        )
    headers = _default_headers(settings, active)
    client_kwargs: dict[str, object] = {
        "api_key": key,
        "base_url": active.base_url,
        "timeout": settings.llm_timeout_seconds,
    }
    if headers:
        client_kwargs["default_headers"] = headers
    return OpenAI(**client_kwargs)


def explain(
    question: str,
    *,
    client: Optional[OpenAI] = None,
    settings: Optional[Settings] = None,
) -> tuple[str, str]:
    """
    Return (answer_text, model_requested).
    Raises LLMError on failure. Never logs the API key or full user content.
    """
    settings = settings or get_settings()
    active = _active_llm(settings)
    model_requested = active.model
    client = client or build_client(settings)

    started = time.perf_counter()
    try:
        response = client.chat.completions.create(
            model=model_requested,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question},
            ],
            temperature=0.4,
            max_tokens=800,
        )
    except AuthenticationError as exc:
        _log_result("explain", started, "auth_error", model_requested, active.provider)
        raise LLMError(
            f"{active.display_name} rejected the API key. "
            f"Check {active.key_env_name} in your server .env.",
            status_code=401,
            category="auth_error",
        ) from exc
    except RateLimitError as exc:
        _log_result("explain", started, "rate_limit", model_requested, active.provider)
        raise LLMError(
            f"{active.display_name} says you hit a rate limit. Wait a moment and try again.",
            status_code=429,
            category="rate_limit",
        ) from exc
    except APITimeoutError as exc:
        _log_result("explain", started, "timeout", model_requested, active.provider)
        timeout_hint = (
            "Is the FreeLLMAPI router running? Try again in a few seconds."
            if active.provider == "freellmapi"
            else "Check your network and try again in a few seconds. "
            "You can raise LLM_TIMEOUT_SECONDS if the model is slow."
        )
        raise LLMError(
            f"{active.display_name} timed out. {timeout_hint}",
            status_code=504,
            category="timeout",
        ) from exc
    except APIConnectionError as exc:
        _log_result(
            "explain", started, "router_unavailable", model_requested, active.provider
        )
        if active.provider == "freellmapi":
            message = (
                "Could not reach the FreeLLMAPI router. Start it separately "
                "(default address is in FREELLMAPI_BASE_URL), then try again."
            )
        else:
            message = (
                f"Could not reach {active.display_name}. Check your internet connection "
                f"and that {active.base_url_env_name} is correct "
                f"(default: {active.base_url})."
            )
        raise LLMError(
            message,
            status_code=503,
            category="router_unavailable",
        ) from exc
    except APIStatusError as exc:
        _log_result("explain", started, "upstream_error", model_requested, active.provider)
        if active.provider == "nanogpt":
            message = (
                "NanoGPT returned an error. Try a simpler question, confirm the model "
                f"in {active.model_env_name} (default z-ai/glm-5.3), and if the key is "
                "set to Subscription only, use a Pro model such as z-ai/glm-5.3 or "
                "deepseek/deepseek-v4.1-flash."
            )
        elif active.provider == "freellmapi":
            message = (
                "FreeLLMAPI returned an error from the upstream provider. "
                "Try a simpler question, or check the router logs."
            )
        else:
            message = (
                f"{active.display_name} returned an error. "
                f"Try a simpler question, or pick another {active.model_env_name}."
            )
        raise LLMError(
            message,
            status_code=502,
            category="upstream_error",
        ) from exc
    except LLMError:
        raise
    except Exception as exc:  # noqa: BLE001
        _log_result("explain", started, "unexpected", model_requested, active.provider)
        raise LLMError(
            f"Something unexpected went wrong talking to {active.display_name}. "
            "Try again later.",
            status_code=502,
            category="unexpected",
        ) from exc

    choice = response.choices[0].message.content if response.choices else None
    if not choice or not str(choice).strip():
        _log_result(
            "explain", started, "empty_response", model_requested, active.provider
        )
        raise LLMError(
            f"{active.display_name} returned an empty answer. Try rephrasing your question.",
            status_code=502,
            category="empty_response",
        )

    _log_result("explain", started, "ok", model_requested, active.provider)
    # Prefer model_requested only — do not trust/expose upstream model names unless reliable
    return str(choice).strip(), model_requested


def _log_result(
    endpoint: str,
    started: float,
    result: str,
    model_requested: str,
    provider: str,
) -> None:
    duration_ms = int((time.perf_counter() - started) * 1000)
    logger.info(
        "endpoint=%s duration_ms=%s result=%s provider=%s model_requested=%s",
        endpoint,
        duration_ms,
        result,
        provider,
        model_requested,
    )
