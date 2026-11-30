# Architecture — API Learning Lab

Short teaching notes on **why** this app is shaped the way it is.

## Big picture

```
Browser (PWA)  →  FastAPI (this repo)  →  OpenRouter (or any OpenAI-compatible API)
     │                    │
     │                    └─ reads LLM_API_KEY from server .env
     └─ localStorage for notes + quiz (no accounts)
```

One `uvicorn` process serves **both** the static frontend and the JSON API. That is the simplest Windows handoff: one command, one URL (`http://127.0.0.1:8000`).

## Why vanilla HTML / CSS / JS?

- No build step, no Node toolchain, no framework upgrades.
- NJ can open a file, read it top-to-bottom, and change copy or CSS without learning React.
- For a personal learning lab, clarity beats abstraction.

## Why localStorage?

- Notes and quiz scores are personal and device-local.
- Works offline once the service worker has cached the shell.
- No database, no login, no sync bugs to debug on day one.
- Tradeoff: clearing site data wipes notes; that is acceptable for this scope.

## Why a Python backend proxy for AI?

The LLM API key must **never** live in browser JavaScript. Anyone can open DevTools and read it.

Flow:

1. UI sends `{ "question": "…" }` to `POST /api/explain`.
2. FastAPI loads `LLM_API_KEY` from `.env` on the server.
3. Backend calls the provider with the official OpenAI Python SDK (`base_url` from env).
4. UI receives `{ "answer": "…", "model_requested": "…" }`.

Default provider is **OpenRouter** (`https://openrouter.ai/api/v1`). The same three env vars also work for APInex, a local FreeLLMAPI router, or any other OpenAI-compatible endpoint — just change `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL`.

If the provider is down or the key is missing, the API returns a **beginner-friendly** error. The UI shows that message honestly — no fake AI.

## Why mock the LLM in tests?

Automated tests must not depend on NJ’s OpenRouter account or the network. Mocks make CI and local `pytest` deterministic. They also avoid accidental key use or credit spend from this workspace.

**One real check remains for NJ after handoff** (see README): with a real `LLM_API_KEY` in `.env`, call `POST /api/explain` once from PowerShell.

## Cache strategy (service worker)

| Resource | Strategy | Why |
|----------|----------|-----|
| HTML, CSS, JS, icons, starter JSON | Cache-first (`all-shell-v3`) | Notes + quiz work offline |
| `/api/*` | Network only | Never treat a stale AI answer as success |
| Activate | Delete old cache names | Version bump = clean update |

Offline AI message is intentional: explanations need the backend **and** the LLM provider.

## Explicit Save (not autosave)

Beginners lose track of “did it save?” Dirty-state + confirm-on-discard is one clear path: edit → Save, or Cancel and confirm discard.

## Security habits baked in

- `.gitignore` blocks `.env` and virtualenvs.
- `.env.example` has placeholders only.
- Logs record endpoint, duration, result category, requested model — not keys, not full prompts.
