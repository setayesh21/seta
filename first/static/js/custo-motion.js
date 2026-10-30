/* MYFIT / homepage-only motion. Native scrolling, photo parallax, restrained reveals.
   Imported exclusively by first/templates/index.html; does not affect other pages. */
(() => {
  "use strict";
  const root = document.querySelector(".landing-custo");
  if (!root) return;

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const hero = root.querySelector("[data-hero-track]");
  const photo = hero && hero.querySelector("[data-hero-photo] img");
  const frame = hero && hero.querySelector("[data-hero-photo]");
  const layers = Array.from(root.querySelectorAll("[data-hero-lag]")).map(element => {
    const type = element.dataset.heroLag;
    return {
      element,
      speed: {copy: .23, wordmark: .30, label: .18, scroll: .21}[type] || .18,
      ease: {copy: .085, wordmark: .063, label: .090, scroll: .075}[type] || .08,
      current: 0,
      target: 0
    };
  });
  const clamp = (x, low, high) => Math.max(low, Math.min(high, x));
  let photoTarget = 0;
  let photoCurrent = 0;
  let moving = false;
  let rafPending = false;

  // Keep the user-approved photographic motion unchanged:
  // 0.22px parallax displacement per 1px of document scroll,
  // 10% catch-up per frame. Layers use stronger, different ratios.
  function measureHero() {
    if (!hero || reduced.matches) return;
    const rect = hero.getBoundingClientRect();
    const scroll = clamp(-rect.top, 0, Math.max(1, rect.height));
    photoTarget = scroll * .22;
    if (frame && window.innerWidth <= 800) {
      photoTarget = Math.min(photoTarget, frame.clientHeight * .38);
    }
    const mobile = window.innerWidth <= 800;
    layers.forEach(layer => {
      const cap = layer.element.dataset.heroLag === "wordmark" ? 105 : 82;
      layer.target = mobile ? Math.min(scroll * layer.speed, cap) : scroll * layer.speed;
    });
    if (!moving) {
      moving = true;
      window.requestAnimationFrame(paintHero);
    }
  }
  function paintHero() {
    if (reduced.matches) {
      moving = false;
      return;
    }
    let needsNextFrame = false;
    if (photo) {
      photoCurrent += (photoTarget - photoCurrent) * .10;
      if (Math.abs(photoTarget - photoCurrent) < .12) photoCurrent = photoTarget;
      photo.style.setProperty("--photo-lag", photoCurrent.toFixed(2) + "px");
      if (Math.abs(photoTarget - photoCurrent) >= .12) needsNextFrame = true;
    }
    layers.forEach(layer => {
      layer.current += (layer.target - layer.current) * layer.ease;
      if (Math.abs(layer.target - layer.current) < .12) layer.current = layer.target;
      layer.element.style.setProperty("--hero-lag-y", layer.current.toFixed(2) + "px");
      if (Math.abs(layer.target - layer.current) >= .12) needsNextFrame = true;
    });
    if (needsNextFrame) window.requestAnimationFrame(paintHero);
    else moving = false;
  }

  function frameScroll() {
    rafPending = false;
    measureHero();
  }
  function onScroll() {
    if (rafPending) return;
    rafPending = true;
    window.requestAnimationFrame(frameScroll);
  }
  window.addEventListener("scroll", onScroll, {passive: true});
  window.addEventListener("resize", onScroll, {passive: true});
  onScroll();

  // CSS hides only elements observed by this real IntersectionObserver.
  if (!reduced.matches && "IntersectionObserver" in window) {
    const reveal = Array.from(root.querySelectorAll("[data-reveal]"));
    root.classList.add("js-reveal");
    const observer = new IntersectionObserver((entries, self) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-revealed");
          self.unobserve(entry.target);
        }
      });
    }, {threshold: .08, rootMargin: "0px 0px -22px 0px"});
    reveal.forEach(element => {
      element.classList.add("will-reveal");
      observer.observe(element);
    });
  }

  const steps = Array.from(root.querySelectorAll("[data-step]"));
  if (steps.length && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          steps.forEach(step => step.classList.toggle("is-active", step === entry.target));
        }
      });
    }, {rootMargin: "-12% 0px -64% 0px", threshold: 0});
    steps.forEach(step => observer.observe(step));
  }

  // Program, expert and journal cards now use a single unobtrusive
  // IntersectionObserver reveal. No card rotation, pinning or scroll scrub.
  const gsap = window.gsap;
  const ScrollTrigger = window.ScrollTrigger;
  if (reduced.matches || !gsap || !ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);

  // Images open gently as they pass the reading line; the hero image is
  // intentionally excluded to preserve its established independent parallax.
  Array.from(root.querySelectorAll("[data-image-reveal] img")).forEach(image => {
    gsap.fromTo(image, {scale: 1.10}, {
      scale: 1, ease: "none",
      scrollTrigger: {
        trigger: image.parentElement,
        start: "top 95%",
        end: "bottom 25%",
        scrub: .65
      }
    });
  });
  window.addEventListener("load", () => ScrollTrigger.refresh(), {once: true});
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => ScrollTrigger.refresh());
  }
})();