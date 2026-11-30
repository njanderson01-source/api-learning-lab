# API Learning Lab

Personal Progressive Web App for learning **Python** and **APIs**.

- **Notes** — create, search, edit, delete study notes (saved in this browser).
- **Quiz** — beginner multiple-choice with teaching feedback; scores remembered locally.
- **Explain with AI** — optional tutor via **OpenRouter** (or any OpenAI-compatible API). Online only.

Built for NJ: simple, clear, one path. No accounts, no cloud deploy required for the app itself.

## Offline vs online

**Normal browser use works without installing the PWA.** The service worker is an enhancement, not a gate. Open `http://127.0.0.1:8000` in Chrome/Edge and use Notes + Quiz immediately while the backend is up.

| Feature | Offline (after first successful load + SW install) | Online |
|---------|------------------------------------------------------|--------|
| Notes CRUD | **Yes** — localStorage + cached shell | Yes |
| Quiz | **Yes** — cached questions + local scores | Yes |
| Cached frontend assets | **Yes** | Yes |
| AI Explain | **No** | Needs **all** of: uvicorn backend + internet + valid `LLM_API_KEY` in `.env` + provider reachable |

If AI cannot run, the UI shows an honest error — never a fake answer.

## Architecture

```mermaid
flowchart LR
  UI[Browser PWA<br/>vanilla HTML/CSS/JS] -->|/api/*| API[FastAPI + Uvicorn]
  UI -->|localStorage| LS[(Notes + quiz scores)]
  API -->|OpenAI SDK<br/>custom base_url| LLM[OpenRouter<br/>openrouter.ai/api/v1]
  API -.->|serves| UI
```

ASCII:

```
  Frontend (PWA)  --->  FastAPI (this repo)  --->  OpenRouter (cloud)
       |                      |
       +-- localStorage       +-- .env has LLM_API_KEY (never in the browser)
```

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

Set:

- `LLM_API_KEY` — your OpenRouter key from [openrouter.ai/keys](https://openrouter.ai/keys) (never commit this file)
- `LLM_BASE_URL` — default `https://openrouter.ai/api/v1`
- `LLM_MODEL` — default `openrouter/free` (routes to free models)

### 5) Start API Learning Lab

```powershell
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 6) Open the app

In Chrome (or Edge): [http://127.0.0.1:8000](http://127.0.0.1:8000)

One process serves the UI and the API.

## Other OpenAI-compatible providers

The backend only needs three settings. To use something other than OpenRouter, change `.env`:

| Provider | `LLM_BASE_URL` | Key style | Example `LLM_MODEL` |
|----------|----------------|-----------|---------------------|
| **OpenRouter** (default) | `https://openrouter.ai/api/v1` | `sk-or-…` | `openrouter/free` |
| APInex | `https://api.apinex.bond/v1` | `sk-apx-…` | `free/glm-5.3-flash` |
| Local FreeLLMAPI | `http://localhost:3001/v1` | local unified key | `auto` |

## Tests vs real OpenRouter handoff

There are **two different kinds of checks**. Do not mix them up.

### 1) Mocked automated tests (safe anytime)

From the `backend` folder, with the venv activated (`pytest.ini` sets the Python path):

```powershell
cd path\to\api-learning-lab\backend
pytest -q
```

These tests verify request handling, validation, response shape, timeouts, and safe error messages. The LLM client is **always mocked**.

- Never contacts OpenRouter
- Never needs your real API key
- Never consumes credits or free-tier quota

### 2) ONE real local E2E test (NJ only, after handoff on Windows)

Automated tests cannot prove *your* OpenRouter account works. Run this yourself once:

1. Your **private** key is only in local `.env` as `LLM_API_KEY` (never commit it)
2. uvicorn is serving this app
3. In the app: open a note → type a simple question (or tap **Use this note**) → **Ask AI**
4. Confirm an `answer` appears (or use PowerShell below)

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
| Message about AI not configured / set `LLM_API_KEY` | Missing `.env` or still using the placeholder | `Copy-Item .env.example .env` at the **project root**, then put your real OpenRouter key in `LLM_API_KEY` |
| API key rejected (401-style message) | Invalid key | Re-copy the key from [openrouter.ai/keys](https://openrouter.ai/keys); no quotes/spaces; restart uvicorn |
| Could not reach the LLM provider | No internet / wrong `LLM_BASE_URL` | Check Wi‑Fi; confirm URL includes `/api/v1` for OpenRouter |
| Upstream / empty / provider error | Model outage, credits, or bad model id | Try again; check OpenRouter dashboard; try another `LLM_MODEL` |
| Timed out | Slow model or network | Wait and retry; keep questions short |
| Rate limit / free-tier message | Quota or rate limit | Wait and retry; switch model if you have a paid option |
| Browser says offline / server unreachable | uvicorn not running or wrong URL | Start uvicorn; open exactly `http://127.0.0.1:8000` |

The API never returns your key in error messages. Notes/quiz do not need OpenRouter.

## Offline verification checklist

Do this once after the app has loaded successfully with the backend running:

1. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) while online.
2. Chrome DevTools → **Application** → **Service Workers** — confirm a worker is registered for this origin.
3. Application → **Cache Storage** — confirm a cache named like `all-shell-v3` exists.
4. DevTools → **Network** → check **Offline** (or disable network).
5. Reload the page.
6. **Notes:** open a starter note, edit, Save, search/filter — should work.
7. **Quiz:** start quiz, answer one question, see educational feedback — should work.
8. **AI:** open a note → Ask AI → you must see a clear message that AI needs the backend + LLM provider (not a fake answer).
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
{"answer":"…","model_requested":"openrouter/free"}
```

Validation errors (missing / blank / too long) → **422** with FastAPI detail.  
Config / provider / timeout / rate limit / upstream → beginner-friendly JSON errors. The API key is never returned.

## Limitations

- Local-only personal use; not a multi-user product.
- API key secrecy depends on keeping `.env` off git and off the frontend.
- No accounts, no sync across devices.
- AI quality depends on your OpenRouter (or other provider) setup and network.
- Clearing browser site data deletes notes and quiz progress.

## Project layout

See the repository tree under `backend/` and `frontend/`. Design rationale: [ARCHITECTURE.md](ARCHITECTURE.md).
