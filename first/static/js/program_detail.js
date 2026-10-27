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
  const observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("pf-in-view");
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.08, rootMargin: "0px 0px -25px 0px" });

  reveals.forEach(function (element, index) {
    // Stagger adjacent session rows, without delaying far-down content by page index.
    if (element.classList.contains("pf-day")) {
      const siblings = element.parentElement.querySelectorAll(".pf-day");
      const position = Array.prototype.indexOf.call(siblings, element);
      element.style.setProperty("--pf-reveal-delay", String(Math.min(position % 5, 4) * 65) + "ms");
    }
    observer.observe(element);
  });
  page.classList.add("pf-motion-on");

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
