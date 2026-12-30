# Changelog — API Learning Lab

## 2026-12-18 — FreeLLMAPI, OpenRouter, and NanoGPT provider options

- `LLM_PROVIDER` chooses `freellmapi` (default), `openrouter`, or `nanogpt`
- FreeLLMAPI defaults stay `http://localhost:3001/v1` so local testing still works
- NanoGPT defaults: `https://api.nano-gpt.com/api/v1`, key `NANOGPT_API_KEY`, model `z-ai/glm-5.3`
- Switch NanoGPT models with `NANOGPT_MODEL=deepseek/deepseek-v4.1-flash`
- Service worker cache bumped to `all-shell-v3`
- Mocked pytest suite covers provider selection and still never calls a real provider

## 2026-10-22 — Initial local release

- Local PWA: Notes, Quiz, About, Explain with AI
- FastAPI backend: `GET /api/health`, `POST /api/explain` (`{question}` → `{answer, model_requested}`)
- FreeLLMAPI via OpenAI SDK; key only in local `.env` (never in the browser)
- Offline: notes + quiz via service worker; AI requires backend + a configured provider
- Mocked pytest suite; no real provider calls in automated tests
- Docs: README, ARCHITECTURE
- Starter note example for API fundamentals matches the `{question}` request body
