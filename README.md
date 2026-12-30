# API Learning Lab

A local Python lab for learning how to call LLM APIs: study notes, a short quiz, and an optional AI tutor that talks to FreeLLMAPI, OpenRouter, or NanoGPT through a FastAPI backend.

## Why I built it

I am learning AI evaluation and human-AI interaction by building small tools I can actually run and inspect. This lab keeps the API key on the server, shows honest errors when a provider is missing, and lets me practice the request/response contract instead of treating the model as a black box.

## What it does

- **Notes** — create, search, filter, edit, and delete study notes. Saves use an explicit Save button. Notes stay in the browser (`localStorage`). Four starter notes cover Python variables, API fundamentals, JSON, and HTTP status codes.
- **Quiz** — seven beginner multiple-choice questions on Python, APIs, and JSON, with teaching feedback after each answer. Last score, best score, and attempt count stay in the browser.
- **Explain with AI** — from a note, ask a question (or fill one from the note). The browser calls this app’s `POST /api/explain`. The backend reads the selected provider from `.env` and calls that provider with the OpenAI Python SDK. If AI is not configured, the UI shows the error. It does not invent an answer.
- **Offline shell** — after the first successful load, a service worker can cache the frontend so notes and quiz still work offline. AI explain always needs the backend and a configured provider.
- **PWA install** — optional. A normal browser tab is enough.

One `uvicorn` process serves both the frontend and the JSON API.

### Providers

Pick one with `LLM_PROVIDER` in `.env`:

| `LLM_PROVIDER` | Default base URL | Key | Default model |
|----------------|------------------|-----|---------------|
| `freellmapi` (default) | `http://localhost:3001/v1` | `FREELLMAPI_API_KEY` | `auto` |
| `openrouter` | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | `openrouter/free` |
| `nanogpt` | `https://api.nano-gpt.com/api/v1` | `NANOGPT_API_KEY` | `z-ai/glm-5.3` |

Each provider’s base URL is configurable (`FREELLMAPI_BASE_URL`, `OPENROUTER_BASE_URL`, `NANOGPT_BASE_URL`). The backend uses the OpenAI SDK with that `base_url`, so you can point the selected provider at another OpenAI-compatible Chat Completions endpoint (for example xAI’s Grok API) and set the matching key and model. `LLM_PROVIDER` still has to be one of the three names above. This repo does not install FreeLLMAPI or any other provider.

## How to run locally

**Python 3.11 or newer is required.** A current install of `backend/requirements.txt` pulls FastAPI, Uvicorn, and pydantic-settings versions that need Python 3.11+. This was verified on Python 3.12.3.

### 1. Clone and enter the repo

```bash
git clone https://github.com/njanderson01-source/api-learning-lab.git
cd api-learning-lab
```

### 2. Create a virtual environment and install dependencies

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

### 3. Configure environment (placeholders only in git)

macOS / Linux:

```bash
cp .env.example .env
```

Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

Edit `.env`. Keep `LLM_PROVIDER=freellmapi` for a local FreeLLMAPI router, or set it to `openrouter` or `nanogpt`. Fill in **only the key for the provider you chose**. Never commit `.env`.

- **FreeLLMAPI:** start your local router so it listens where `FREELLMAPI_BASE_URL` points (default `http://localhost:3001/v1`).
- **OpenRouter:** create a key at [https://openrouter.ai/keys](https://openrouter.ai/keys).
- **NanoGPT:** create a key at [https://nano-gpt.com/api](https://nano-gpt.com/api). Do not append `/chat/completions` to `NANOGPT_BASE_URL`; the OpenAI SDK adds that path.

Restart uvicorn after you edit `.env`.

### 4. Start the app

From the `backend` directory, with the virtual environment still active:

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Notes and quiz work without an AI key. AI explain needs the matching key in `.env` and a reachable provider.

Default bind is `127.0.0.1` (this machine only). For another device on the same Wi-Fi, start uvicorn with `--host 0.0.0.0` and open `http://YOUR-LAN-IP:8000`. That is still local network use, not a cloud deploy.

### 5. Run tests

From the `backend` directory:

```bash
pytest -q
```

These tests mock the LLM client. They do not call FreeLLMAPI, OpenRouter, or NanoGPT, and they do not need a real API key.

## Tech stack

- Python 3.11+ (FastAPI, Uvicorn, Pydantic Settings, OpenAI SDK, HTTPX)
- Vanilla HTML, CSS, and JavaScript (no frontend build step)
- Browser `localStorage` for notes and quiz progress
- Service worker + web app manifest for optional offline/PWA use
- pytest with a mocked LLM client

## Project status

Learning project and working local MVP. It runs on one machine, has no accounts, and does not sync across devices. There is no hosted demo. AI quality depends on the provider and model you configure.

## Verification

Automated tests live in `backend/tests`. From `backend`, with dependencies installed:

```bash
pytest -q
```

On this pass (Python 3.12.3): **20 passed**. There is no separate frontend build or typecheck step.

A local smoke check of the running app returned `GET /api/health` 200, frontend assets 200, `POST /api/explain` 503 with a missing-key message when `.env` still had placeholders, and 422 for a blank question.

## How it was built

Built by NJ Anderson with Kimi (Moonshot AI), with later changes by Cursor coding agents. NJ scoped, directed, tested, and reviewed the work.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 NJ Anderson.

Design notes: [ARCHITECTURE.md](ARCHITECTURE.md). Change history: [CHANGELOG.md](CHANGELOG.md).
