/* API Learning Lab service worker
 * Cache-first for app shell + data JSON.
 * Network-only for /api/* (AI + health).
 */
const CACHE_NAME = "all-shell-v3";
const PRECACHE = [
  "/",
  "/index.html",
  "/css/styles.css",
  "/js/app.js",
  "/js/notes.js",
  "/js/quiz.js",
  "/js/api.js",
  "/js/storage.js",
  "/js/sw-register.js",
  "/data/starter-notes.json",
  "/data/quiz-questions.json",
  "/icons/icon-192.png",
  "/icons/icon-512.png",
  "/manifest.webmanifest",
];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE_NAME).then(function (cache) {
      return cache.addAll(PRECACHE);
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(
        keys.map(function (key) {
          if (key !== CACHE_NAME) return caches.delete(key);
        })
      );
    }).then(function () {
      return self.clients.claim();
    })
  );
});

self.addEventListener("fetch", function (event) {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // API: always network (never cache AI/health as success)
  if (url.pathname.startsWith("/api/")) {
    event.respondWith(
      fetch(req).catch(function () {
        return new Response(
          JSON.stringify({
            error:
              "AI explanations need the backend and a configured LLM provider (OpenRouter). You're offline or the server is unreachable.",
          }),
          { status: 503, headers: { "Content-Type": "application/json" } }
        );
      })
    );
    return;
  }

  // Shell: cache-first, then network and update cache
  event.respondWith(
    caches.match(req).then(function (cached) {
      if (cached) return cached;
      return fetch(req).then(function (res) {
        if (!res || res.status !== 200 || res.type === "opaque") return res;
        const copy = res.clone();
        caches.open(CACHE_NAME).then(function (cache) {
          cache.put(req, copy);
        });
        return res;
      });
    })
  );
});
