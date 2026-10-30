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
  const rows = Array.from(root.querySelectorAll("[data-tilt-row]")).map(row => ({
    row, cards: Array.from(row.querySelectorAll("[data-tilt-card]"))
  }));
  const clamp = (x, low, high) => Math.max(low, Math.min(high, x));
  let photoTarget = 0;
  let photoCurrent = 0;
  let moving = false;
  let rafPending = false;
  let galleryManagedByGsap = false;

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

  // The card rows make a short, subtle tilt during normal vertical scrolling.
  // No pinned scene, horizontal displacement or forced completion.
  function paintNativeTilt() {
    if (galleryManagedByGsap || reduced.matches) return;
    rows.forEach(({row, cards}, rowIndex) => {
      const rect = row.getBoundingClientRect();
      const t = clamp((window.innerHeight * .89 - rect.top) /
        Math.max(1, window.innerHeight * .55 + rect.height), 0, 1);
      cards.forEach((card, i) => {
        const dir = (i % 2 === 0 ? -1 : 1) * (rowIndex ? -1 : 1);
        const phase = Math.sin(t * Math.PI);
        const x = dir * phase * 13;
        const y = (i % 2 ? 7 : -7) * phase;
        const deg = dir * phase * (3.4 + i * .35);
        card.style.transform = "translate3d(" + x.toFixed(2) + "px," +
          y.toFixed(2) + "px,0) rotate(" + deg.toFixed(2) + "deg)";
      });
    });
  }
  function frameScroll() {
    rafPending = false;
    measureHero();
    paintNativeTilt();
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

  const gsap = window.gsap;
  const ScrollTrigger = window.ScrollTrigger;
  if (reduced.matches || !gsap || !ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  galleryManagedByGsap = true;

  // Lightweight horizontal card tilt. Each group is driven by its own short
  // viewport window; no duplicated content, no pin and no scroll hijacking.
  rows.forEach(({row, cards}, rowIndex) => {
    cards.forEach((card, i) => {
      const dir = (i % 2 === 0 ? -1 : 1) * (rowIndex ? -1 : 1);
      const distance = 11 + i * 2;
      gsap.fromTo(card, {x: 0, y: 0, rotation: 0}, {
        x: dir * distance, y: i % 2 ? 7 : -8,
        rotation: dir * (3.4 + i * .35),
        ease: "none",
        scrollTrigger: {
          trigger: row,
          start: "top 92%",
          end: "bottom 45%",
          scrub: .7,
          invalidateOnRefresh: true
        }
      });
    });
  });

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