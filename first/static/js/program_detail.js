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
})();
