/**
 * Backend client. Browser talks only to this app's FastAPI — never to the LLM provider.
 */
(function (global) {
  const OFFLINE_AI_MSG =
    "AI explanations need the backend and a configured AI provider. You're offline or the server is unreachable.";

  async function healthCheck() {
    const res = await fetch("/api/health", { method: "GET", cache: "no-store" });
    if (!res.ok) throw new Error("Health check failed (" + res.status + ")");
    return res.json();
  }

  /**
   * @param {string} question
   * @returns {Promise<{ answer: string, model_requested: string }>}
   */
  async function explain(question) {
    if (!navigator.onLine) {
      const err = new Error(OFFLINE_AI_MSG);
      err.code = "offline";
      throw err;
    }

    let res;
    try {
      res = await fetch("/api/explain", {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ question: question }),
      });
    } catch {
      const err = new Error(OFFLINE_AI_MSG);
      err.code = "network";
      throw err;
    }

    let data = null;
    try {
      data = await res.json();
    } catch {
      data = null;
    }

    if (!res.ok) {
      let message = OFFLINE_AI_MSG;
      if (res.status === 422 && data && data.detail) {
        // FastAPI validation errors — pick the first beginner-friendly message
        if (Array.isArray(data.detail) && data.detail[0] && data.detail[0].msg) {
          message = data.detail[0].msg.replace(/^Value error,\s*/i, "");
        } else if (typeof data.detail === "string") {
          message = data.detail;
        }
      } else {
        const detail = data && data.detail;
        if (typeof detail === "string") message = detail;
        else if (detail && typeof detail === "object" && detail.error) message = detail.error;
        else if (data && data.error) message = data.error;
        else if (res.status === 401) {
          message = "The server API key was rejected. Check the matching key in .env for the provider in LLM_PROVIDER.";
        } else if (res.status === 429) {
          message = "Rate limit hit. Wait a moment and try again.";
        } else if (res.status === 503 || res.status === 504 || res.status === 502) {
          message =
            "The backend could not complete the AI request (provider down, timeout, or missing key). Check LLM_PROVIDER and the matching key in .env.";
        }
      }
      const err = new Error(message);
      err.code = "http-" + res.status;
      err.status = res.status;
      throw err;
    }

    return data;
  }

  global.ALLApi = {
    OFFLINE_AI_MSG,
    healthCheck,
    explain,
  };
})(window);
