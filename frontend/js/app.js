/**
 * Tab router + connection status.
 */
(function () {
  const views = ["notes", "quiz", "about"];

  function $(id) {
    return document.getElementById(id);
  }

  function setConnectionStatus(state, message) {
    const el = $("connection-status");
    el.textContent = message;
    el.classList.remove("online", "offline");
    if (state) el.classList.add(state);
  }

  async function refreshHealth() {
    if (!navigator.onLine) {
      setConnectionStatus(
        "offline",
        "Offline — notes & quiz still work. AI needs the backend."
      );
      return;
    }
    try {
      const data = await ALLApi.healthCheck();
      if (data && data.status === "ok") {
        setConnectionStatus("online", "Backend online — AI explain available if the selected provider is configured.");
      } else {
        setConnectionStatus("offline", "Backend responded unexpectedly.");
      }
    } catch {
      setConnectionStatus(
        "offline",
        "Backend unreachable — notes & quiz work offline; AI will not."
      );
    }
  }

  async function showView(name) {
    if (views.indexOf(name) === -1) name = "notes";

    if (name !== "notes" && window.ALLNotes && ALLNotes.canLeave) {
      const ok = await ALLNotes.canLeave();
      if (!ok) return;
    }

    views.forEach(function (v) {
      const panel = $("view-" + v);
      const tab = $("tab-" + v);
      const on = v === name;
      panel.hidden = !on;
      panel.classList.toggle("hidden", !on);
      tab.classList.toggle("active", on);
      tab.setAttribute("aria-selected", on ? "true" : "false");
    });

    if (location.hash !== "#" + name) {
      history.replaceState(null, "", "#" + name);
    }
  }

  function bindTabs() {
    document.querySelectorAll(".tab-nav .tab").forEach(function (btn) {
      btn.addEventListener("click", function () {
        showView(btn.getAttribute("data-view"));
      });
    });
  }

  document.addEventListener("DOMContentLoaded", async function () {
    bindTabs();
    await ALLNotes.init();
    await ALLQuiz.init();

    const initial = (location.hash || "#notes").replace("#", "");
    await showView(initial);

    window.addEventListener("hashchange", function () {
      showView((location.hash || "#notes").replace("#", ""));
    });

    window.addEventListener("online", refreshHealth);
    window.addEventListener("offline", refreshHealth);
    refreshHealth();
    setInterval(refreshHealth, 30000);
  });
})();
