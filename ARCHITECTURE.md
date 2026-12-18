# Architecture — API Learning Lab

Short teaching notes on **why** this app is shaped the way it is.

## Big picture

```
Browser (PWA)  →  FastAPI (this repo)  →  FreeLLMAPI, OpenRouter, or NanoGPT
     │                    │
     │                    └─ reads the matching provider key from server .env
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

The provider API key must **never** live in browser JavaScript. Anyone can open DevTools and read it.

Flow:

1. UI sends `{ "question": "…" }` to `POST /api/explain`.
2. FastAPI reads `LLM_PROVIDER` and the matching key from `.env` on the server.
3. Backend calls that provider with the official OpenAI Python SDK (`base_url` from env).
4. UI receives `{ "answer": "…", "model_requested": "…" }`.

Default provider is **FreeLLMAPI** at `http://localhost:3001/v1`, so local testing still works. Set `LLM_PROVIDER=openrouter` or `LLM_PROVIDER=nanogpt` to use a cloud provider. NanoGPT defaults to `https://api.nano-gpt.com/api/v1` and `z-ai/glm-5.3`.

If the provider is down or the key is missing, the API returns a **beginner-friendly** error. The UI shows that message honestly — no fake AI.

## Why mock the LLM in tests?

Automated tests must not depend on NJ’s machine having a router on port 3001, or on a cloud account. Mocks make CI and local `pytest` deterministic. They also avoid accidental key use or network calls from this workspace.

**One real check remains for NJ after handoff** (see README): with the chosen provider configured and a real key in `.env`, call `POST /api/explain` once from PowerShell.

## Cache strategy (service worker)

| Resource | Strategy | Why |
|----------|----------|-----|
| HTML, CSS, JS, icons, starter JSON | Cache-first (`all-shell-v3`) | Notes + quiz work offline |
| `/api/*` | Network only | Never treat a stale AI answer as success |
| Activate | Delete old cache names | Version bump = clean update |

Offline AI message is intentional: explanations need the backend **and** the chosen provider.

## Explicit Save (not autosave)

Beginners lose track of “did it save?” Dirty-state + confirm-on-discard is one clear path: edit → Save, or Cancel and confirm discard.

## Security habits baked in

- `.gitignore` blocks `.env` and virtualenvs.
- `.env.example` has placeholders only.
- Logs record endpoint, duration, result category, requested model — not keys, not full prompts.
