# FINAL QA Report — API Learning Lab

**Project path:** `/workspace/api-learning-lab`  
**Date:** 2026-10-22 (America/Chicago)  
**Status:** Ship-ready for personal local use (mocked tests green; real FreeLLMAPI E2E deferred to NJ on Windows)

> **2026-12-18 update:** AI now supports three providers via `LLM_PROVIDER`: FreeLLMAPI (default, `http://localhost:3001/v1`), OpenRouter, and NanoGPT (`NANOGPT_API_KEY`, default model `z-ai/glm-5.3`). Historical sections below still describe the Oct 2026 FreeLLMAPI ship.

---

## 1. What works

| Area | Status | Notes |
|------|--------|-------|
| FastAPI health | Pass | Exact JSON per brief |
| FastAPI explain contract | Pass | Body `{question}` → `{answer, model_requested}` |
| Validation | Pass | Missing / blank / >2000 chars → 422 beginner-friendly |
| Missing config | Pass | Placeholder key → 503, no key leak |
| Mocked LLM errors | Pass | Connection, timeout, rate limit mapped cleanly |
| Static frontend via uvicorn | Pass | One process serves UI + API |
| Notes CRUD + search + topic filter | Pass | Explicit Save; dirty discard confirm |
| Delete protection | Pass | Confirm dialog + 8s Undo toast |
| Starter notes | Pass | 4 seeds including Python variables, API fundamentals, JSON |
| Quiz | Pass | 7 beginner questions; feedback; score; retry; localStorage progress |
| PWA manifest + icons 192/512 | Pass | Real PNGs (Pillow), not placeholders |
| Service worker | Pass | `all-shell-v1`, precache shell, network-only `/api/*`, old cache cleanup |
| Offline messaging | Pass | About tab + README + AI error copy are explicit |
| Browser without PWA install | Pass | SW is enhancement only (`sw-register.js` fails soft) |

---

## 2. What was tested

### A) Mocked automated tests (this workspace)

```text
cd /workspace/api-learning-lab/backend
../.venv/bin/pytest -q
→ 11 passed
```

Coverage:

- `GET /api/health` exact payload
- `POST /api/explain` success shape (`answer`, `model_requested`)
- Invalid input (missing field, blank, too long) → 422
- Missing configuration → 503 safe message
- Router unavailable / timeout / rate limit (unit + route level) → safe errors
- **Never** contacted `localhost:3001`
- **Never** used a real FreeLLMAPI key
- **Never** consumed provider credits / free-tier quota

### B) Manual smoke in this workspace (no real FreeLLMAPI)

- Started `uvicorn app.main:app --host 127.0.0.1 --port 8000`
- `curl` health → 200 exact JSON
- `curl` explain with placeholder `.env` → 503 beginner message (expected)
- `curl` blank question → 422
- Frontend `/`, CSS/JS/data/icons/manifest/`sw.js` → all 200
- Starter notes count 4; quiz questions count 7
- Manifest: name, standalone, 192 + 512 icons
- SW source: versioned cache + `/api/` network path

### C) Real FreeLLMAPI E2E — **not run here** (by design)

This cloud workspace must **not** call NJ’s FreeLLMAPI. The **one** real handoff test is for NJ on Windows after setup. See README § “ONE real local E2E test” and troubleshooting table.

**Handoff test (NJ):** FreeLLMAPI running + private key only in local `.env` → Ask AI with a simple question on the Explain UI (or PowerShell `Invoke-RestMethod`) → confirm `answer` returns.

---

## 3. Known limits

- Local-only; no accounts, no sync, no cloud deploy.
- AI requires uvicorn + FreeLLMAPI + valid `FREELLMAPI_API_KEY` + provider connectivity.
- Default bind `127.0.0.1` is this machine only; phone install needs intentional `--host 0.0.0.0` + LAN IP.
- Clearing site data wipes notes/quiz progress.
- AI quality/availability depends entirely on NJ’s FreeLLMAPI + provider setup.
- `.env` at project root is gitignored; do not commit real keys.

---

## 4. Deviations from the earliest brief (intentional)

| Earlier draft | Final (NJ-confirmed) | Why |
|---------------|----------------------|-----|
| Explain body `topic` / `question` / `context` | Body only `{ "question" }` | Final contract clarification |
| Response `explanation` + upstream `model` | `answer` + `model_requested` (from env) | Safer, simpler; avoid unreliable upstream model names |
| Env `FREELLMAPI_KEY` | `FREELLMAPI_API_KEY` | Exact name NJ confirmed |
| Autosave option | Explicit Save + dirty confirm | Clearer for beginners |
| Delete confirm only | Confirm **and** Undo toast | Accidental deletion protection |

---

## 5. File tree summary

```text
/workspace/api-learning-lab/
  README.md
  ARCHITECTURE.md
  FINAL-QA-REPORT.md
  .env.example
  .gitignore
  backend/
    requirements.txt
    pytest.ini
    app/
      main.py, config.py, llm.py, schemas.py
      routes/health.py, routes/explain.py
    tests/
      conftest.py, test_health.py, test_explain.py
  frontend/
    index.html, manifest.webmanifest, sw.js
    css/styles.css
    js/app.js, notes.js, quiz.js, api.js, storage.js, sw-register.js
    data/starter-notes.json, quiz-questions.json
    icons/icon-192.png, icon-512.png
```

(Plus local `.venv/` and placeholder `.env` for smoke — not for commit.)

---

## 6. Windows PowerShell handoff

Full exact commands live in **README.md** sections:

- Setup on Windows (PowerShell)
- Tests vs real FreeLLMAPI handoff
- Troubleshooting that real E2E test
- Offline verification checklist
- Android Chrome install steps

---

## 7. Remaining gaps

1. **Real FreeLLMAPI E2E** — NJ must run once on Windows (documented; not executable safely here).
2. **Service worker registration** — verified by serving `sw.js` and register script; full Chrome Application panel check is on NJ’s machine.
3. **Phone LAN install** — optional; requires binding beyond `127.0.0.1` (documented).

No failing tests. Core notes/quiz/API flows are not broken. **Ship-ready** for local personal handoff with the one real AI check left to NJ.

## Post-QC fix (2026-10-22)
Grok Bot PASS WITH GAPS: updated `seed-api-fundamentals` example to `{ "question" }` only; migrate existing localStorage copies that still show topic+question; bumped SW cache to `all-shell-v2`.
