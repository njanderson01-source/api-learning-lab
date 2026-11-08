/**
 * Notes CRUD with explicit Save + dirty confirmation.
 */
(function (global) {
  let notes = [];
  let editingId = null;
  let snapshot = null; // last saved form values for dirty check
  let confirmResolver = null;
  let undoBuffer = null;
  let undoTimer = null;

  const els = {};

  function $(id) {
    return document.getElementById(id);
  }

  function cacheEls() {
    els.list = $("notes-list");
    els.editor = $("note-editor");
    els.form = $("note-form");
    els.id = $("note-id");
    els.title = $("note-title");
    els.topic = $("note-topic");
    els.explanation = $("note-explanation");
    els.example = $("note-example");
    els.dirty = $("dirty-hint");
    els.search = $("notes-search");
    els.topicFilter = $("notes-topic-filter");
    els.btnNew = $("btn-new-note");
    els.btnCancel = $("btn-cancel-note");
    els.btnDelete = $("btn-delete-note");
    els.btnAi = $("btn-ai-explain");
    els.btnAiFromNote = $("btn-ai-from-note");
    els.aiQuestion = $("ai-question");
    els.aiResult = $("ai-result");
    els.editorHeading = $("editor-heading");
    els.dialog = $("confirm-dialog");
    els.confirmTitle = $("confirm-title");
    els.confirmMessage = $("confirm-message");
    els.confirmOk = $("confirm-ok");
    els.confirmCancel = $("confirm-cancel");
    els.undoToast = $("undo-toast");
    els.undoToastMsg = $("undo-toast-msg");
    els.btnUndo = $("btn-undo-delete");
  }

  function isDirty() {
    if (!snapshot || els.editor.hidden) return false;
    return (
      els.title.value !== snapshot.title ||
      els.topic.value !== snapshot.topic ||
      els.explanation.value !== snapshot.explanation ||
      els.example.value !== snapshot.example
    );
  }

  function updateDirtyHint() {
    const dirty = isDirty();
    els.dirty.hidden = !dirty;
    els.dirty.classList.toggle("hidden", !dirty);
  }

  function takeSnapshot() {
    snapshot = {
      title: els.title.value,
      topic: els.topic.value,
      explanation: els.explanation.value,
      example: els.example.value,
    };
    updateDirtyHint();
  }

  function confirmDialog(title, message) {
    return new Promise(function (resolve) {
      confirmResolver = resolve;
      els.confirmTitle.textContent = title;
      els.confirmMessage.textContent = message;
      els.dialog.hidden = false;
      els.dialog.classList.remove("hidden");
      els.confirmOk.focus();
    });
  }

  function closeDialog(result) {
    els.dialog.hidden = true;
    els.dialog.classList.add("hidden");
    if (confirmResolver) {
      confirmResolver(result);
      confirmResolver = null;
    }
  }

  async function ensureSeeded() {
    notes = ALLStorage.loadNotes();
    if (notes.length === 0 && !ALLStorage.wasSeeded()) {
      els.list.innerHTML = '<p class="loading-state">Loading starter notes…</p>';
      try {
        const res = await fetch("/data/starter-notes.json", { cache: "no-store" });
        if (!res.ok) throw new Error("Could not load starter notes");
        const seed = await res.json();
        notes = seed;
        ALLStorage.saveNotes(notes);
        ALLStorage.markSeeded();
      } catch (err) {
        els.list.innerHTML =
          '<p class="error-state">Could not load starter notes. You can still create your own.</p>';
        console.warn(err);
      }
    }

    // One-time content fix: older seed showed explain body with topic+question.
    var patched = false;
    notes = notes.map(function (n) {
      if (
        n.id === "seed-api-fundamentals" &&
        typeof n.example === "string" &&
        n.example.indexOf('"topic"') !== -1
      ) {
        patched = true;
        return Object.assign({}, n, {
          example:
            'GET /api/health\n→ 200 {"status": "ok", "message": "..."}\n\nPOST /api/explain\nBody: {"question": "What is GET?"}',
          updatedAt: new Date().toISOString(),
        });
      }
      return n;
    });
    if (patched) ALLStorage.saveNotes(notes);
  }

  function uniqueTopics() {
    const set = new Set();
    notes.forEach(function (n) {
      if (n.topic) set.add(n.topic);
    });
    return Array.from(set).sort(function (a, b) {
      return a.localeCompare(b);
    });
  }

  function refreshTopicFilter() {
    const current = els.topicFilter.value;
    const topics = uniqueTopics();
    els.topicFilter.innerHTML = '<option value="">All topics</option>';
    topics.forEach(function (t) {
      const opt = document.createElement("option");
      opt.value = t;
      opt.textContent = t;
      els.topicFilter.appendChild(opt);
    });
    if (topics.indexOf(current) !== -1) els.topicFilter.value = current;
  }

  function filteredNotes() {
    const q = (els.search.value || "").trim().toLowerCase();
    const topic = els.topicFilter.value;
    return notes.filter(function (n) {
      if (topic && n.topic !== topic) return false;
      if (!q) return true;
      const hay = [n.title, n.topic, n.explanation, n.example || ""].join(" ").toLowerCase();
      return hay.indexOf(q) !== -1;
    });
  }

  function renderList() {
    refreshTopicFilter();
    const items = filteredNotes().slice().sort(function (a, b) {
      return (b.updatedAt || "").localeCompare(a.updatedAt || "");
    });

    if (!items.length) {
      els.list.innerHTML =
        '<p class="empty-state">No notes match. Try clearing search, or create a new note.</p>';
      return;
    }

    els.list.innerHTML = "";
    items.forEach(function (n) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "note-card";
      btn.setAttribute("aria-label", "Open note: " + n.title);
      const preview = (n.explanation || "").slice(0, 160);
      btn.innerHTML =
        '<h3></h3><p class="note-meta"></p><p class="note-preview"></p>';
      btn.querySelector("h3").textContent = n.title;
      btn.querySelector(".note-meta").innerHTML =
        '<span class="topic-pill"></span><span class="updated"></span>';
      btn.querySelector(".topic-pill").textContent = n.topic || "General";
      const updated = n.updatedAt ? new Date(n.updatedAt) : null;
      btn.querySelector(".updated").textContent = updated
        ? "Updated " + updated.toLocaleString()
        : "";
      btn.querySelector(".note-preview").textContent = preview;
      btn.addEventListener("click", function () {
        openEditor(n.id);
      });
      els.list.appendChild(btn);
    });
  }

  function showEditor(show) {
    els.editor.hidden = !show;
    els.editor.classList.toggle("hidden", !show);
    if (show) {
      els.list.classList.add("hidden");
    } else {
      els.list.classList.remove("hidden");
      editingId = null;
      snapshot = null;
      els.aiResult.textContent = "";
      els.aiResult.className = "ai-result";
      els.aiQuestion.value = "";
    }
  }

  function openEditor(id) {
    const note = notes.find(function (n) {
      return n.id === id;
    });
    if (!note) return;
    editingId = id;
    els.editorHeading.textContent = "Edit note";
    els.id.value = note.id;
    els.title.value = note.title || "";
    els.topic.value = note.topic || "";
    els.explanation.value = note.explanation || "";
    els.example.value = note.example || "";
    els.btnDelete.hidden = false;
    showEditor(true);
    takeSnapshot();
    els.title.focus();
  }

  function openNew() {
    editingId = null;
    els.editorHeading.textContent = "New note";
    els.id.value = "";
    els.title.value = "";
    els.topic.value = "";
    els.explanation.value = "";
    els.example.value = "";
    els.btnDelete.hidden = true;
    showEditor(true);
    takeSnapshot();
    els.title.focus();
  }

  async function maybeDiscard() {
    if (!isDirty()) return true;
    return confirmDialog(
      "Discard changes?",
      "You have unsaved changes. Leave without saving?"
    );
  }

  function persistFromForm() {
    const now = new Date().toISOString();
    const payload = {
      id: els.id.value || ALLStorage.uuid(),
      title: els.title.value.trim(),
      topic: els.topic.value.trim(),
      explanation: els.explanation.value.trim(),
      example: els.example.value.trim(),
      createdAt: now,
      updatedAt: now,
    };

    if (!payload.title || !payload.topic || !payload.explanation) {
      alert("Please fill in Title, Topic, and Explanation.");
      return false;
    }

    const idx = notes.findIndex(function (n) {
      return n.id === payload.id;
    });
    if (idx >= 0) {
      payload.createdAt = notes[idx].createdAt || now;
      notes[idx] = payload;
    } else {
      notes.unshift(payload);
    }
    ALLStorage.saveNotes(notes);
    editingId = payload.id;
    els.id.value = payload.id;
    els.btnDelete.hidden = false;
    els.editorHeading.textContent = "Edit note";
    takeSnapshot();
    renderList();
    return true;
  }

  async function onCancel() {
    if (!(await maybeDiscard())) return;
    showEditor(false);
    renderList();
  }

  function hideUndoToast() {
    if (!els.undoToast) return;
    els.undoToast.hidden = true;
    els.undoToast.classList.add("hidden");
  }

  function showUndoToast(title) {
    if (!els.undoToast) return;
    els.undoToastMsg.textContent = "Deleted \"" + title + "\". Undo?";
    els.undoToast.hidden = false;
    els.undoToast.classList.remove("hidden");
    if (undoTimer) clearTimeout(undoTimer);
    undoTimer = setTimeout(function () {
      undoBuffer = null;
      hideUndoToast();
    }, 8000);
  }

  function onUndoDelete() {
    if (!undoBuffer) return;
    notes.unshift(undoBuffer.note);
    // Keep a stable order: re-sort by updatedAt after restore is fine via renderList
    ALLStorage.saveNotes(notes);
    undoBuffer = null;
    if (undoTimer) clearTimeout(undoTimer);
    hideUndoToast();
    renderList();
  }

  async function onDelete() {
    if (!editingId) return;
    const ok = await confirmDialog(
      "Delete note?",
      "This removes the note from this browser. You can Undo for a few seconds afterward."
    );
    if (!ok) return;
    const removed = notes.find(function (n) {
      return n.id === editingId;
    });
    if (!removed) return;
    notes = notes.filter(function (n) {
      return n.id !== editingId;
    });
    ALLStorage.saveNotes(notes);
    undoBuffer = { note: removed };
    snapshot = null;
    showEditor(false);
    renderList();
    showUndoToast(removed.title || "note");
  }

  function fillQuestionFromNote() {
    const title = els.title.value.trim() || "this note";
    const topic = els.topic.value.trim();
    const base = topic
      ? "Explain \"" + title + "\" (topic: " + topic + ") more simply for a beginner."
      : "Explain \"" + title + "\" more simply for a beginner.";
    els.aiQuestion.value = base;
    els.aiQuestion.focus();
  }

  async function onAiExplain() {
    els.aiResult.className = "ai-result";
    els.aiResult.textContent = "Asking the tutor…";
    els.btnAi.disabled = true;
    if (els.btnAiFromNote) els.btnAiFromNote.disabled = true;

    const question = els.aiQuestion.value.trim();
    if (!question) {
      els.aiResult.className = "ai-result err";
      els.aiResult.textContent = "Type a question first, or tap \"Use this note\".";
      els.btnAi.disabled = false;
      if (els.btnAiFromNote) els.btnAiFromNote.disabled = false;
      return;
    }

    try {
      const data = await ALLApi.explain(question);
      els.aiResult.className = "ai-result ok";
      const meta = data.model_requested ? "\n\n— model requested: " + data.model_requested : "";
      els.aiResult.textContent = (data.answer || "") + meta;
    } catch (err) {
      els.aiResult.className = "ai-result err";
      els.aiResult.textContent = err.message || ALLApi.OFFLINE_AI_MSG;
    } finally {
      els.btnAi.disabled = false;
      if (els.btnAiFromNote) els.btnAiFromNote.disabled = false;
    }
  }

  async function init() {
    cacheEls();

    els.confirmOk.addEventListener("click", function () {
      closeDialog(true);
    });
    els.confirmCancel.addEventListener("click", function () {
      closeDialog(false);
    });
    els.dialog.addEventListener("click", function (e) {
      if (e.target === els.dialog) closeDialog(false);
    });

    els.btnNew.addEventListener("click", async function () {
      if (els.editor.hidden === false && !(await maybeDiscard())) return;
      openNew();
    });
    els.btnCancel.addEventListener("click", onCancel);
    els.btnDelete.addEventListener("click", onDelete);
    if (els.btnUndo) els.btnUndo.addEventListener("click", onUndoDelete);
    els.btnAi.addEventListener("click", onAiExplain);
    if (els.btnAiFromNote) els.btnAiFromNote.addEventListener("click", fillQuestionFromNote);

    els.form.addEventListener("submit", function (e) {
      e.preventDefault();
      persistFromForm();
    });

    ["input", "change"].forEach(function (evt) {
      els.form.addEventListener(evt, updateDirtyHint);
    });

    els.search.addEventListener("input", renderList);
    els.topicFilter.addEventListener("change", renderList);

    await ensureSeeded();
    notes = ALLStorage.loadNotes();
    renderList();
    showEditor(false);
  }

  /** Called by tab router before leaving Notes if needed */
  async function canLeave() {
    if (els.editor && !els.editor.hidden && isDirty()) {
      return maybeDiscard();
    }
    return true;
  }

  global.ALLNotes = { init: init, canLeave: canLeave, renderList: renderList };
})(window);
