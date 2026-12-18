# Changelog — API Learning Lab

## 2026-12-18 — FreeLLMAPI, OpenRouter, and NanoGPT provider options

- `LLM_PROVIDER` chooses `freellmapi` (default), `openrouter`, or `nanogpt`
- FreeLLMAPI defaults stay `http://localhost:3001/v1` so local testing still works
- NanoGPT defaults: `https://api.nano-gpt.com/api/v1`, key `NANOGPT_API_KEY`, model `z-ai/glm-5.3`
- Switch NanoGPT models with `NANOGPT_MODEL=deepseek/deepseek-v4.1-flash`
- README explains how to set a NanoGPT key to **Subscription only**
- Service worker cache bumped to `all-shell-v3`
- Mocked pytest suite covers provider selection; still never calls a real provider

## 2026-10-22 — Initial ship (local handoff)

- Personal PWA: Notes, Quiz, About, Explain with AI
- FastAPI backend: `GET /api/health`, `POST /api/explain` (`{question}` → `{answer, model_requested}`)
- FreeLLMAPI via OpenAI SDK; key only in local `.env` (never in browser)
- Offline: notes + quiz via service worker (`all-shell-v2`); AI requires backend + FreeLLMAPI
- Mocked pytest suite (11 tests); no real FreeLLMAPI calls in CI/workspace
- Docs: README (Windows PowerShell handoff), ARCHITECTURE, FINAL-QA-REPORT
- Post-QC: API fundamentals starter note example matches `{question}` only; localStorage patch for old seeds

### Known follow-up for NJ

- Real FreeLLMAPI end-to-end test on Windows (documented in README)
