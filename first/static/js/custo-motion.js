/* MyFit landing-only motion. Shared main-branch UI scripts remain untouched. */
(() => {
  "use strict";
  const landing = document.querySelector(".landing-custo");
  if (!landing) return; // No animations, listeners or side effects on other pages.

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const hero = landing.querySelector("[data-scroll-hero]");
  const heroTrack = landing.querySelector(".custo-hero-track");
  const gallery = landing.querySelector("[data-tilt-gallery]");
  const programs = Array.from(landing.querySelectorAll('[data-tilt-row="programs"] [data-tilt-card]'));
  const experts = Array.from(landing.querySelectorAll('[data-tilt-row="experts"] [data-tilt-card]'));
  const bounded = value => Math.max(0, Math.min(1, value));
  let rafWaiting = false;

  // Accessible fallback — always functional if a third-party CDN is unavailable.
  function nativeMotionFrame() {
    rafWaiting = false;
    if (reduced.matches) return;
    if (hero && heroTrack && !landing.classList.contains("has-gsap")) {
      const rect = heroTrack.getBoundingClientRect();
      const distance = Math.max(1, heroTrack.offsetHeight - window.innerHeight);
      hero.style.setProperty("--hero-p", bounded(-rect.top / distance).toFixed(4));
    }
    if (gallery && !landing.classList.contains("has-gsap")) {
      const rect = gallery.getBoundingClientRect();
      const denominator = Math.max(1, rect.height + window.innerHeight);
      const t = bounded((window.innerHeight - rect.top) / denominator);
      programs.forEach((card, i) => {
        const k = t * (i % 2 === 0 ? -1 : 1);
        card.style.transform = "translate3d(" + (k * 14).toFixed(2) + "px," + (-t * 9).toFixed(2) + "px,0) rotate(" + (k * 4).toFixed(2) + "deg)";
      });
      experts.forEach((card, i) => {
        const k = t * (i % 2 === 0 ? 1 : -1);
        card.style.transform = "translate3d(" + (k * 12).toFixed(2) + "px," + (t * 7).toFixed(2) + "px,0) rotate(" + (k * 4).toFixed(2) + "deg)";
      });
    }
  }
  function scheduleFrame() {
    if (rafWaiting) return;
    rafWaiting = true;
    window.requestAnimationFrame(nativeMotionFrame);
  }
  window.addEventListener("scroll", scheduleFrame, { passive: true });
  window.addEventListener("resize", scheduleFrame, { passive: true });
  scheduleFrame();

  function fallbackReveal() {
    if (reduced.matches || !("IntersectionObserver" in window)) return;
    landing.classList.add("js-reveal");
    const observer = new IntersectionObserver((entries, self) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-revealed");
          self.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -20px 0px", threshold: .08 });
    landing.querySelectorAll("[data-reveal]").forEach(node => {
      node.classList.add("will-reveal");
      observer.observe(node);
    });
  }

  const gsap = window.gsap, ScrollTrigger = window.ScrollTrigger;
  if (reduced.matches || !gsap || !ScrollTrigger) {
    fallbackReveal();
    return;
  }

  gsap.registerPlugin(ScrollTrigger);
  landing.classList.add("has-gsap");
  const mm = gsap.matchMedia();
  const desktop = "(min-width: 1025px) and (prefers-reduced-motion: no-preference)";
  const touchLayout = "(max-width: 1024px) and (prefers-reduced-motion: no-preference)";
  const anyMotion = "(prefers-reduced-motion: no-preference)";

  mm.add(desktop, () => {
    if (!hero || !heroTrack) return;
    let lenis = null, lenisTicker = null;
    if (window.Lenis && gsap.ticker) {
      try {
        lenis = new window.Lenis({ autoRaf: false, lerp: .11, smoothWheel: true, syncTouch: false, anchors: true, allowNestedScroll: true });
        lenis.on("scroll", ScrollTrigger.update);
        lenisTicker = seconds => lenis.raf(seconds * 1000);
        gsap.ticker.add(lenisTicker);
        gsap.ticker.lagSmoothing(0);
      } catch (_) {
        if (lenis) lenis.destroy();
        lenis = null;
        lenisTicker = null;
      }
    }

    const photo = hero.querySelector("[data-hero-photo]");
    const wordmark = hero.querySelector("[data-hero-wordmark]");
    const intro = hero.querySelectorAll("[data-hero-intro]");
    const outro = hero.querySelector("[data-hero-outro]");
    if (photo && wordmark) {
      gsap.set(wordmark, { xPercent: -50, x: 0, y: 0, scale: 1, transformOrigin: "50% 100%" });
      gsap.set(photo, { x: 0, yPercent: 0, scale: 1.04 });
      if (outro) gsap.set(outro, { autoAlpha: 0, y: 65 });
      const film = gsap.timeline({
        defaults: { ease: "none" },
        scrollTrigger: {
          id: "myfit-green-film",
          trigger: heroTrack,
          start: "top top+=68",
          end: () => "+=" + Math.round(window.innerHeight * 1.16),
          pin: hero,
          pinSpacing: true,
          scrub: .8,
          anticipatePin: 1,
          invalidateOnRefresh: true
        }
      });
      film
        .to(intro, { y: -100, autoAlpha: 0, duration: .4 }, 0)
        .to(photo, { yPercent: -12, xPercent: -5, scale: 1.18, duration: .48 }, 0)
        .to(wordmark, { y: -75, x: -35, scale: 1.25, duration: .48 }, .02)
        .to(hero, { backgroundColor: "#dceccb", duration: .42 }, .50)
        .to(photo, { yPercent: -20, scale: .91, autoAlpha: 0, duration: .38 }, .53)
        .to(wordmark, { y: -165, autoAlpha: 0, duration: .28 }, .55);
      if (outro) film.to(outro, { y: 0, autoAlpha: 1, duration: .30 }, .65)
          .to(outro, { y: -30, autoAlpha: 0, duration: .14 }, .94);
    }

    // A short two-row tilt, not a long horizontal scrub or hidden first card.
    if (gallery) {
      const all = programs.concat(experts);
      const pinFits = gallery.offsetHeight <= window.innerHeight * .94;
      const sequence = gsap.timeline({
        defaults: { ease: "none" },
        scrollTrigger: {
          id: "myfit-two-rows-tilt",
          trigger: gallery,
          start: pinFits ? "top top+=68" : "top 80%",
          end: () => pinFits ? "+=" + Math.round(window.innerHeight * .52) : "bottom 40%",
          pin: pinFits ? gallery : false,
          pinSpacing: true,
          scrub: .65,
          anticipatePin: 1,
          invalidateOnRefresh: true
        }
      });
      // Translate no more than 22px, rotate up to 5 degrees. Every card starts fully visible.
      all.forEach((card, i) => {
        const polarity = i % 2 === 0 ? -1 : 1;
        const invert = i >= programs.length ? -1 : 1;
        sequence.to(card, {
          x: polarity * invert * (13 + i % 3 * 4),
          y: i % 2 ? 9 : -12,
          rotation: polarity * invert * (3.2 + i % 3 * .85),
          duration: .46
        }, .10);
        sequence.to(card, {
          x: polarity * invert * 5,
          y: 0,
          rotation: polarity * invert * .6,
          duration: .36
        }, .58);
      });
    }
    return () => {
      if (lenisTicker) gsap.ticker.remove(lenisTicker);
      if (lenis) lenis.destroy();
      if (hero) hero.style.removeProperty("--hero-p");
    };
  });

  mm.add(touchLayout, () => {
    // Native touch scrolling; the first item remains at the start of each strip.
    if (hero && heroTrack) {
      const photo = hero.querySelector("[data-hero-photo]");
      if (photo) gsap.fromTo(photo, { yPercent: 0 }, {
        yPercent: -9, ease: "none",
        scrollTrigger: { trigger: heroTrack, start: "top top", end: "bottom top", scrub: .5 }
      });
    }
    if (gallery) {
      programs.concat(experts).forEach((card, i) => {
        gsap.fromTo(card, { rotation: 0, y: 0 }, {
          rotation: i % 2 ? 3 : -3, y: i % 2 ? 7 : -7, ease: "none",
          scrollTrigger: { trigger: gallery, start: "top 90%", end: "bottom 30%", scrub: .6 }
        });
      });
    }
  });

  mm.add(anyMotion, () => {
    gsap.utils.toArray(".landing-custo [data-reveal]:not(.custo-tilt-card)").forEach(node => {
      gsap.fromTo(node, { autoAlpha: 0, y: 28 }, {
        autoAlpha: 1, y: 0, duration: .8, ease: "power2.out",
        scrollTrigger: { trigger: node, start: "top 95%", once: true }
      });
    });
    const process = landing.querySelector(".custo-process");
    const processImg = process && process.querySelector("[data-process-photo] img");
    if (processImg) gsap.fromTo(processImg, { scale: 1.08 }, {
      scale: 1, ease: "none",
      scrollTrigger: { trigger: process, start: "top 80%", end: "bottom 20%", scrub: .6 }
    });
    const steps = Array.from(landing.querySelectorAll("[data-step]"));
    steps.forEach((step, i) => ScrollTrigger.create({
      trigger: step, start: "top 60%", end: "bottom 40%",
      onToggle(self) {
        if (self.isActive) steps.forEach((s, j) => s.classList.toggle("is-active", i === j));
      }
    }));
  });
  window.addEventListener("load", () => ScrollTrigger.refresh(), { once: true });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => ScrollTrigger.refresh());
})();