# Changelog — API Learning Lab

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
