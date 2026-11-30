"""OpenAI SDK wrapper for an OpenAI-compatible provider (default: OpenRouter)."""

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

from .config import Settings, get_settings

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
        "sk-or-replace-with-your-real-key",
        "sk-apx-replace-with-your-real-key",
        "freellmapi-replace-me",
        "freellmapi-replace-with-your-real-local-key",
    }
)


class LLMError(Exception):
    """Raised when the LLM call fails in a way the API should report to the client."""

    def __init__(self, message: str, status_code: int = 502, category: str = "upstream"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.category = category


def _default_headers(settings: Settings) -> dict[str, str]:
    """OpenRouter reads these; other OpenAI-compatible APIs usually ignore them."""
    headers: dict[str, str] = {}
    referer = (settings.openrouter_http_referer or "").strip()
    title = (settings.openrouter_app_title or "").strip()
    if referer:
        headers["HTTP-Referer"] = referer
    if title:
        headers["X-Title"] = title
    return headers


def build_client(settings: Optional[Settings] = None) -> OpenAI:
    settings = settings or get_settings()
    key = (settings.llm_api_key or "").strip()
    if key in _PLACEHOLDER_KEYS:
        raise LLMError(
            "AI is not configured yet. On the server, copy .env.example to .env "
            "and set LLM_API_KEY to your OpenRouter key from https://openrouter.ai/keys.",
            status_code=503,
            category="missing_config",
        )
    return OpenAI(
        api_key=key,
        base_url=settings.llm_base_url,
        timeout=settings.llm_timeout_seconds,
        default_headers=_default_headers(settings),
    )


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
    model_requested = settings.llm_model or "openrouter/free"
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
        _log_result("explain", started, "auth_error", model_requested)
        raise LLMError(
            "The LLM provider rejected the API key. Check LLM_API_KEY in your server .env "
            "(OpenRouter: https://openrouter.ai/keys).",
            status_code=401,
            category="auth_error",
        ) from exc
    except RateLimitError as exc:
        _log_result("explain", started, "rate_limit", model_requested)
        raise LLMError(
            "The LLM provider says you hit a rate limit. Wait a moment and try again.",
            status_code=429,
            category="rate_limit",
        ) from exc
    except APITimeoutError as exc:
        _log_result("explain", started, "timeout", model_requested)
        raise LLMError(
            "The LLM provider timed out. Check your network and try again in a few seconds.",
            status_code=504,
            category="timeout",
        ) from exc
    except APIConnectionError as exc:
        _log_result("explain", started, "router_unavailable", model_requested)
        raise LLMError(
            "Could not reach the LLM provider. Check your internet connection and that "
            "LLM_BASE_URL is correct (OpenRouter default: https://openrouter.ai/api/v1).",
            status_code=503,
            category="router_unavailable",
        ) from exc
    except APIStatusError as exc:
        _log_result("explain", started, "upstream_error", model_requested)
        raise LLMError(
            "The LLM provider returned an error. "
            "Try a simpler question, check your OpenRouter credits, or pick another LLM_MODEL.",
            status_code=502,
            category="upstream_error",
        ) from exc
    except LLMError:
        raise
    except Exception as exc:  # noqa: BLE001
        _log_result("explain", started, "unexpected", model_requested)
        raise LLMError(
            "Something unexpected went wrong talking to the LLM provider. Try again later.",
            status_code=502,
            category="unexpected",
        ) from exc

    choice = response.choices[0].message.content if response.choices else None
    if not choice or not str(choice).strip():
        _log_result("explain", started, "empty_response", model_requested)
        raise LLMError(
            "The LLM provider returned an empty answer. Try rephrasing your question.",
            status_code=502,
            category="empty_response",
        )

    _log_result("explain", started, "ok", model_requested)
    # Prefer model_requested only — do not trust/expose upstream model names unless reliable
    return str(choice).strip(), model_requested


def _log_result(endpoint: str, started: float, result: str, model_requested: str) -> None:
    duration_ms = int((time.perf_counter() - started) * 1000)
    logger.info(
        "endpoint=%s duration_ms=%s result=%s model_requested=%s",
        endpoint,
        duration_ms,
        result,
        model_requested,
    )
