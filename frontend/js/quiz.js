/**
 * Data-driven quiz from quiz-questions.json. Progress in localStorage.
 */
(function (global) {
  let questions = [];
  let order = [];
  let index = 0;
  let score = 0;
  let answered = false;

  const els = {};

  function $(id) {
    return document.getElementById(id);
  }

  function cacheEls() {
    els.intro = $("quiz-intro");
    els.active = $("quiz-active");
    els.results = $("quiz-results");
    els.stats = $("quiz-stats");
    els.progress = $("quiz-progress");
    els.question = $("quiz-question");
    els.choices = $("quiz-choices");
    els.feedback = $("quiz-feedback");
    els.next = $("btn-next-question");
    els.start = $("btn-start-quiz");
    els.retry = $("btn-retry-quiz");
    els.home = $("btn-quiz-home");
    els.score = $("quiz-score");
  }

  function show(which) {
    [els.intro, els.active, els.results].forEach(function (el) {
      const on = el === which;
      el.hidden = !on;
      el.classList.toggle("hidden", !on);
    });
  }

  function renderStats() {
    const p = ALLStorage.loadQuizProgress();
    const parts = [];
    if (p.completedCount) parts.push("Completed " + p.completedCount + " time(s)");
    if (p.lastScore != null && p.lastTotal != null) {
      parts.push("Last: " + p.lastScore + "/" + p.lastTotal);
    }
    if (p.bestScore != null && p.bestTotal != null) {
      parts.push("Best: " + p.bestScore + "/" + p.bestTotal);
    }
    els.stats.textContent = parts.length ? parts.join(" · ") : "No attempts yet — good time to start.";
  }

  async function loadQuestions() {
    if (questions.length) return;
    const res = await fetch("/data/quiz-questions.json", { cache: "no-store" });
    if (!res.ok) throw new Error("Could not load quiz questions");
    questions = await res.json();
    if (!Array.isArray(questions) || questions.length < 5) {
      throw new Error("Quiz data is incomplete");
    }
  }

  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const t = a[i];
      a[i] = a[j];
      a[j] = t;
    }
    return a;
  }

  function startQuiz() {
    order = shuffle(questions.map(function (_, i) {
      return i;
    }));
    index = 0;
    score = 0;
    answered = false;
    show(els.active);
    renderQuestion();
  }

  function currentQ() {
    return questions[order[index]];
  }

  function renderQuestion() {
    const q = currentQ();
    answered = false;
    els.progress.textContent = "Question " + (index + 1) + " of " + order.length;
    els.question.textContent = q.question;
    els.feedback.hidden = true;
    els.feedback.classList.add("hidden");
    els.feedback.textContent = "";
    els.next.hidden = true;
    els.next.classList.add("hidden");
    els.choices.innerHTML = "";

    q.choices.forEach(function (label, i) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "choice-btn";
      btn.textContent = label;
      btn.addEventListener("click", function () {
        onChoose(i, btn);
      });
      els.choices.appendChild(btn);
    });
  }

  function onChoose(choiceIndex, btn) {
    if (answered) return;
    answered = true;
    const q = currentQ();
    const correct = choiceIndex === q.correctIndex;
    if (correct) score += 1;

    Array.prototype.forEach.call(els.choices.children, function (child, i) {
      child.disabled = true;
      if (i === q.correctIndex) child.classList.add("correct");
      if (i === choiceIndex && !correct) child.classList.add("incorrect");
    });

    els.feedback.hidden = false;
    els.feedback.classList.remove("hidden");
    els.feedback.className = "quiz-feedback " + (correct ? "ok" : "bad");
    els.feedback.innerHTML =
      "<strong>" +
      (correct ? "Correct." : "Not quite.") +
      "</strong> " +
      escapeHtml(q.explanation);

    els.next.hidden = false;
    els.next.classList.remove("hidden");
    els.next.textContent = index + 1 >= order.length ? "See results" : "Next";
    els.next.focus();
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function finish() {
    const total = order.length;
    const progress = ALLStorage.loadQuizProgress();
    progress.lastScore = score;
    progress.lastTotal = total;
    progress.completedCount = (progress.completedCount || 0) + 1;
    if (
      progress.bestScore == null ||
      score / total > progress.bestScore / (progress.bestTotal || total)
    ) {
      progress.bestScore = score;
      progress.bestTotal = total;
    } else if (
      progress.bestScore === score &&
      (progress.bestTotal || 0) < total
    ) {
      progress.bestTotal = total;
    }
    ALLStorage.saveQuizProgress(progress);

    els.score.textContent = "You scored " + score + " out of " + total + ".";
    show(els.results);
    renderStats();
  }

  function next() {
    if (index + 1 >= order.length) {
      finish();
      return;
    }
    index += 1;
    renderQuestion();
  }

  async function init() {
    cacheEls();
    els.start.addEventListener("click", function () {
      startQuiz();
    });
    els.next.addEventListener("click", next);
    els.retry.addEventListener("click", startQuiz);
    els.home.addEventListener("click", function () {
      show(els.intro);
      renderStats();
    });

    try {
      await loadQuestions();
      renderStats();
      show(els.intro);
    } catch (err) {
      els.intro.innerHTML =
        '<p class="error-state">Could not load quiz questions. Check that data/quiz-questions.json is available.</p>';
      console.warn(err);
    }
  }

  global.ALLQuiz = { init: init };
})(window);
