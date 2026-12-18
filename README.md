# API Learning Lab

Personal Progressive Web App for learning **Python** and **APIs**.

- **Notes** — create, search, edit, delete study notes (saved in this browser).
- **Quiz** — beginner multiple-choice with teaching feedback; scores remembered locally.
- **Explain with AI** — optional tutor via **FreeLLMAPI**, **OpenRouter**, or **NanoGPT** (online only).

Built for NJ: simple, clear, one path. No accounts, no cloud deploy required for the app itself.

## Offline vs online

**Normal browser use works without installing the PWA.** The service worker is an enhancement, not a gate. Open `http://127.0.0.1:8000` in Chrome/Edge and use Notes + Quiz immediately while the backend is up.

| Feature | Offline (after first successful load + SW install) | Online |
|---------|------------------------------------------------------|--------|
| Notes CRUD | **Yes** — localStorage + cached shell | Yes |
| Quiz | **Yes** — cached questions + local scores | Yes |
| Cached frontend assets | **Yes** | Yes |
| AI Explain | **No** | Needs **all** of: uvicorn backend + `LLM_PROVIDER` set + the matching API key in `.env` + a working provider connection |

If AI cannot run, the UI shows an honest error — never a fake answer.

## Architecture

```mermaid
flowchart LR
  UI[Browser PWA<br/>vanilla HTML/CSS/JS] -->|/api/*| API[FastAPI + Uvicorn]
  UI -->|localStorage| LS[(Notes + quiz scores)]
  API -->|OpenAI SDK<br/>custom base_url| LLM[FreeLLMAPI or OpenRouter or NanoGPT]
  API -.->|serves| UI
```

ASCII:

```
  Frontend (PWA)  --->  FastAPI (this repo)  --->  chosen AI provider
       |                      |
       +-- localStorage       +-- .env has the provider key (never in the browser)
```

Pick the provider with `LLM_PROVIDER` in `.env`:

| `LLM_PROVIDER` | Default base URL | Key name | Default model |
|----------------|------------------|----------|---------------|
| `freellmapi` (default) | `http://localhost:3001/v1` | `FREELLMAPI_API_KEY` | `auto` |
| `openrouter` | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | `openrouter/free` |
| `nanogpt` | `https://api.nano-gpt.com/api/v1` | `NANOGPT_API_KEY` | `z-ai/glm-5.3` |

## Setup on Windows (PowerShell)

Exact commands. Run them in order.

### 1) Open the project folder

```powershell
cd path\to\api-learning-lab
```

### 2) Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks scripts, run once (as yourself, not as admin unless required):

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate again.

### 3) Install Python dependencies

```powershell
pip install -r backend\requirements.txt
```

### 4) Configure environment (no real keys in git)

```powershell
Copy-Item .env.example .env
notepad .env
```

Keep `LLM_PROVIDER=freellmapi` for local testing, or switch it to `openrouter` or `nanogpt`. Then fill in **only the key for the provider you chose**.

#### Option A — FreeLLMAPI (local, default)

This is the original local setup. Leave:

- `LLM_PROVIDER=freellmapi`
- `FREELLMAPI_API_KEY` — your **local** FreeLLMAPI key (never commit this file)
- `FREELLMAPI_BASE_URL` — default `http://localhost:3001/v1` is fine if that is where your router listens
- `FREELLMAPI_MODEL` — default `auto`

This project does **not** install FreeLLMAPI. Start your router the way you usually do so it listens where `FREELLMAPI_BASE_URL` points (often `http://localhost:3001`).

#### Option B — OpenRouter

1. Create a key at [https://openrouter.ai/keys](https://openrouter.ai/keys).
2. In `.env` set:
   - `LLM_PROVIDER=openrouter`
   - `OPENROUTER_API_KEY` — your OpenRouter key
   - `OPENROUTER_BASE_URL=https://openrouter.ai/api/v1`
   - `OPENROUTER_MODEL=openrouter/free`

#### Option C — NanoGPT

1. Open [https://nano-gpt.com/api](https://nano-gpt.com/api) and sign in.
2. Click **Create API key**.
3. Open that key’s options, then **Billing**.
4. Set Billing mode to **Subscription only**.  
   With this setting, requests use your NanoGPT Pro allowance and do not spend account balance. A Subscription only key refuses paid models and paid routing.
5. Copy the key.
6. In `.env` set:
   - `LLM_PROVIDER=nanogpt`
   - `NANOGPT_API_KEY` — paste the key (no quotes, no extra spaces)
   - `NANOGPT_BASE_URL=https://api.nano-gpt.com/api/v1`
   - `NANOGPT_MODEL=z-ai/glm-5.3`  
     GLM 5.3 is included in NanoGPT Pro. To switch models, change that one line to:
     `NANOGPT_MODEL=deepseek/deepseek-v4.1-flash`

Do **not** add `/chat/completions` to `NANOGPT_BASE_URL`. The OpenAI SDK adds that path for you.

Restart uvicorn after you edit `.env`.

### 5) Start API Learning Lab

```powershell
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If you chose FreeLLMAPI, start that router first.

### 6) Open the app

In Chrome (or Edge): [http://127.0.0.1:8000](http://127.0.0.1:8000)

One process serves the UI and the API.

## Tests vs real provider handoff

There are **two different kinds of checks**. Do not mix them up.

### 1) Mocked automated tests (safe anytime)

From the `backend` folder, with the venv activated (`pytest.ini` sets the Python path):

```powershell
cd path\to\api-learning-lab\backend
pytest -q
```

These tests verify request handling, validation, response shape, timeouts, provider selection, and safe error messages. The LLM client is **always mocked**.

- Never contacts FreeLLMAPI / `localhost:3001`, OpenRouter, or NanoGPT
- Never needs your real API key
- Never consumes provider credits, Pro allowance, or free-tier quota

### 2) ONE real local E2E test (NJ only, after handoff on Windows)

Automated tests cannot prove *your* provider works. Run this yourself once:

1. `LLM_PROVIDER` matches the provider you want
2. Your **private** key is only in local `.env` (never commit it)
3. If you chose FreeLLMAPI, that router is running
4. uvicorn is serving this app
5. In the app: open a note → type a simple question (or tap **Use this note**) → **Ask AI**
6. Confirm an `answer` appears (or use PowerShell below)

PowerShell equivalent:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/explain `
  -ContentType "application/json" `
  -Body '{"question":"What is an API endpoint?"}'
```

You should see JSON with `answer` and `model_requested`. Notes and quiz still work even if this step fails.

### Troubleshooting that real E2E test

| Symptom | Likely cause | What to do |
|---------|--------------|------------|
| Message about AI not configured / missing key | Missing `.env` or still using a placeholder | `Copy-Item .env.example .env` at the **project root**, set `LLM_PROVIDER`, then put the real key in the matching name (`FREELLMAPI_API_KEY`, `OPENROUTER_API_KEY`, or `NANOGPT_API_KEY`) |
| API key rejected (401-style message) | Invalid key | Re-copy the key; no quotes/spaces; restart uvicorn |
| Could not reach FreeLLMAPI | FreeLLMAPI not running | Start the router first; confirm it is listening on `http://localhost:3001/v1` |
| Could not reach OpenRouter or NanoGPT | No internet or wrong base URL | Check Wi‑Fi; keep the default URLs from `.env.example` |
| NanoGPT refuses the model or asks for balance | Key is Subscription only, and the model is not in Pro | Use `z-ai/glm-5.3` or `deepseek/deepseek-v4.1-flash`; confirm Billing mode is **Subscription only** |
| Upstream / empty / provider error | Provider outage or bad model id | Try a simpler question; copy the exact model id |
| Timed out | Slow model or network | Wait and retry; keep questions short; optionally set `LLM_TIMEOUT_SECONDS=60` |
| Rate limit / quota message | Quota or rate limit | Wait and retry |
| Browser says offline / server unreachable | uvicorn not running or wrong URL | Start uvicorn; open exactly `http://127.0.0.1:8000` |

The API never returns your key in error messages. Notes/quiz do not need an AI provider.

## Offline verification checklist

Do this once after the app has loaded successfully with the backend running:

1. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) while online.
2. Chrome DevTools → **Application** → **Service Workers** — confirm a worker is registered for this origin.
3. Application → **Cache Storage** — confirm a cache named like `all-shell-v3` exists.
4. DevTools → **Network** → check **Offline** (or disable network).
5. Reload the page.
6. **Notes:** open a starter note, edit, Save, search/filter — should work.
7. **Quiz:** start quiz, answer one question, see educational feedback — should work.
8. **AI:** open a note → Ask AI → you must see a clear message that AI needs the backend + a configured provider (not a fake answer).
9. Uncheck Offline / reconnect — health status in the header should recover when uvicorn is still running.

### Android Chrome install steps

1. Serve the app so the phone can reach it (same Wi‑Fi). Default bind is `127.0.0.1` (this PC only). For phone access, start uvicorn with `--host 0.0.0.0` and open `http://YOUR-PC-LAN-IP:8000` on the phone — local network only, still not a cloud deploy.
2. In Chrome on Android, open that URL.
3. Menu (⋮) → **Install app** or **Add to Home screen**.
4. Open from the home screen (standalone display).
5. Optional: repeat the offline checklist above on the phone (Chrome → three-dot → any available offline/devtools path, or toggle airplane mode after the SW has installed).

Remember: install is optional. A normal browser tab is enough.

## API quick reference

### `GET /api/health`

```json
{"status":"ok","message":"API Learning Lab backend is working"}
```

### `POST /api/explain`

Request:

```json
{"question":"What is an API endpoint?"}
```

Success:

```json
{"answer":"…","model_requested":"auto"}
```

`model_requested` is the model from the active provider (`auto`, `openrouter/free`, `z-ai/glm-5.3`, and so on).

Validation errors (missing / blank / too long) → **422** with FastAPI detail.  
Config / provider / timeout / rate limit / upstream → beginner-friendly JSON errors. The API key is never returned.

## Limitations

- Local-only personal use; not a multi-user product.
- API key secrecy depends on keeping `.env` off git and off the frontend.
- No accounts, no sync across devices.
- AI quality depends on the provider and model you choose.
- Clearing browser site data deletes notes and quiz progress.

## Project layout

See the repository tree under `backend/` and `frontend/`. Design rationale: [ARCHITECTURE.md](ARCHITECTURE.md).
