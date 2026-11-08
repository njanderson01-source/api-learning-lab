/**
 * localStorage helpers for notes and quiz progress.
 * Explicit Save in the UI (not autosave) — clearer for beginners.
 */
(function (global) {
  const NOTES_KEY = "all.notes.v1";
  const QUIZ_KEY = "all.quiz.v1";
  const SEEDED_KEY = "all.notes.seeded.v1";

  function safeParse(raw, fallback) {
    try {
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }

  function uuid() {
    if (global.crypto && typeof global.crypto.randomUUID === "function") {
      return global.crypto.randomUUID();
    }
    return "id-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  }

  function loadNotes() {
    return safeParse(localStorage.getItem(NOTES_KEY), []);
  }

  function saveNotes(notes) {
    localStorage.setItem(NOTES_KEY, JSON.stringify(notes));
  }

  function loadQuizProgress() {
    return safeParse(localStorage.getItem(QUIZ_KEY), {
      lastScore: null,
      bestScore: null,
      lastTotal: null,
      bestTotal: null,
      completedCount: 0,
    });
  }

  function saveQuizProgress(progress) {
    localStorage.setItem(QUIZ_KEY, JSON.stringify(progress));
  }

  function wasSeeded() {
    return localStorage.getItem(SEEDED_KEY) === "1";
  }

  function markSeeded() {
    localStorage.setItem(SEEDED_KEY, "1");
  }

  global.ALLStorage = {
    NOTES_KEY,
    QUIZ_KEY,
    uuid,
    loadNotes,
    saveNotes,
    loadQuizProgress,
    saveQuizProgress,
    wasSeeded,
    markSeeded,
  };
})(window);
