/* Accessible staggered entrance for public workout program details.
   Progressive enhancement: without JS, or with reduced motion, all content remains visible. */
(function () {
  "use strict";
  const page = document.querySelector(".pf-page");
  if (!page || !page.querySelector(".pf-hero-v4")) return;

  const reducedMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reducedMotion || !("IntersectionObserver" in window)) return;

  const reveals = Array.from(page.querySelectorAll(".pf-reveal"));
  // Animate the rows that enter the viewport as a wave, not all at once.
  // This also works when the browser restores scroll position on reload.
  const observer = new IntersectionObserver(function (entries) {
    const incoming = entries
      .filter(function (entry) { return entry.isIntersecting; })
      .sort(function (a, b) { return a.boundingClientRect.top - b.boundingClientRect.top; });
    incoming.forEach(function (entry, order) {
      const element = entry.target;
      if (element.closest(".pf-session-index")) {
        const offset = element.classList.contains("pf-day") ? 95 : 0;
        element.style.setProperty("--pf-reveal-delay", String(Math.min(order, 6) * 135 + offset) + "ms");
      }
      element.classList.add("pf-in-view");
      observer.unobserve(element);
    });
  }, { threshold: 0.05, rootMargin: "0px 0px -15px 0px" });

  // Native details toggles replay the motion every time a session is opened.
  // No extra click handler is needed; set delays once for each movement.
  page.querySelectorAll(".pf-day").forEach(function (day) {
    day.querySelectorAll(".pf-movement-entrance").forEach(function (movement, index) {
      movement.style.setProperty("--pf-movement-delay", String(Math.min(index, 10) * 75) + "ms");
    });
  });

  reveals.forEach(function (element) { observer.observe(element); });
  page.classList.add("pf-motion-on");

  // Back/forward cache restores the DOM with "in-view" still set.
  // Reset entrance states so revisiting the page replays the reveal.
  window.addEventListener("pageshow", function (event) {
    if (!event.persisted) return;
    page.classList.remove("pf-motion-on");
    reveals.forEach(function (element) {
      element.classList.remove("pf-in-view");
      observer.observe(element);
    });
    // Force the old animation state to end before starting it anew.
    void page.offsetWidth;
    window.requestAnimationFrame(function () {
      page.classList.add("pf-motion-on");
    });
  });

  // Cycle *illustrative* weekly spacing without touching workout data or counts.
  // Two-cell and three-cell jumps alternate between "one day between" and
  // "two days between" arrangements. No dates or workouts are rescheduled.
  const weekChart = page.querySelector(".pf-session-chart[data-session-count]");
  if (!weekChart) return;

  const weekCells = Array.from(weekChart.querySelectorAll(".pf-session-cell"));
  const configured = Number.parseInt(weekChart.dataset.sessionCount, 10);
  const count = Number.isFinite(configured) ? Math.min(weekCells.length, Math.max(0, configured)) : 0;
  if (weekCells.length !== 7 || count === 0 || count === 7) return;

  const arrangements = [
    [0, 2], [0, 3], [1, 2], [1, 3], [2, 2], [2, 3],
    [3, 2], [3, 3], [4, 2], [4, 3],
  ];
  let nextArrangement = 1; // HTML starts with [0, 2].
  let timer = null;
  let onScreen = false;

  function renderWeekPattern(start, step) {
    const selected = new Set();
    for (let i = 0; i < count; i += 1) {
      selected.add((start + step * i) % 7);
    }
    weekCells.forEach(function (cell, i) {
      cell.classList.toggle("is-filled", selected.has(i));
    });
  }
  function stopWeekCycle() {
    if (timer !== null) {
      window.clearInterval(timer);
      timer = null;
    }
  }
  function startWeekCycle() {
    if (!onScreen || document.hidden || timer !== null) return;
    weekChart.classList.add("is-cycling");
    timer = window.setInterval(function () {
      const [start, step] = arrangements[nextArrangement];
      renderWeekPattern(start, step);
      nextArrangement = (nextArrangement + 1) % arrangements.length;
    }, 2300);
  }
  const weekObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.target !== weekChart) return;
      onScreen = entry.isIntersecting;
      if (onScreen) startWeekCycle();
      else stopWeekCycle();
    });
  }, { threshold: 0.12 });
  weekObserver.observe(weekChart);
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) stopWeekCycle();
    else startWeekCycle();
  });
  window.addEventListener("pagehide", stopWeekCycle);
})();
