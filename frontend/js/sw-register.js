/** Register the service worker (HTTPS or localhost only). */
(function () {
  if (!("serviceWorker" in navigator)) return;

  window.addEventListener("load", function () {
    navigator.serviceWorker
      .register("/sw.js", { scope: "/" })
      .then(function (reg) {
        console.info("[ALL] Service worker registered:", reg.scope);
      })
      .catch(function (err) {
        console.warn("[ALL] Service worker registration failed:", err);
      });
  });
})();
