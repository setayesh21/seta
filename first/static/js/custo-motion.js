/* MyFit landing-only motion. Shared main-branch UI scripts remain untouched. */
(() => {
  "use strict";
  const landing = document.querySelector(".landing-custo");
  if (!landing) return; // No animations, listeners or side effects on other pages.

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const hero = landing.querySelector("[data-scroll-hero]");
  const heroTrack = landing.querySelector(".custo-hero-track");
  const heroPhoto = hero && hero.querySelector("[data-hero-photo] img");
  // All hero layers follow the same scroll but with distinct depth and damping.
  // The photographed image keeps its original 0.22 ratio and 0.10 easing.
  const heroLagLayers = Array.from(landing.querySelectorAll("[data-hero-lag]")).map(element => {
    const type = element.dataset.heroLag;
    const speed = { copy: .10, stamp: .14, wordmark: .075, number: .10, scroll: .045 };
    const ease = { copy: .085, stamp: .065, wordmark: .055, number: .07, scroll: .08 };
    return { element, speed: speed[type] || .08, ease: ease[type] || .07, target: 0, current: 0 };
  });
  const gallery = landing.querySelector("[data-tilt-gallery]");
  const programs = Array.from(landing.querySelectorAll('[data-tilt-row="programs"] [data-tilt-card]'));
  const experts = Array.from(landing.querySelectorAll('[data-tilt-row="experts"] [data-tilt-card]'));
  const bounded = value => Math.max(0, Math.min(1, value));
  let rafWaiting = false;

  // The hero scrolls normally. Only the photograph moves at a slightly slower
  // rate: the user scrolls 100px, the image catches up by roughly 22px.
  // Interpolating the image transform (not the page scroll) creates the delayed,
  // weighty feeling while keeping the photograph visually inside its hero frame.
  let photoTarget = 0;
  let photoCurrent = 0;
  let photoAnimating = false;
  let galleryFramePending = false;

  function drawPhotoLag() {
    if (reduced.matches) {
      photoAnimating = false;
      return;
    }
    let stillMoving = false;
    if (heroPhoto) {
      // Original, user-approved image behaviour: 22% scroll ratio, 10% catch-up.
      photoCurrent += (photoTarget - photoCurrent) * 0.10;
      if (Math.abs(photoTarget - photoCurrent) < 0.12) photoCurrent = photoTarget;
      heroPhoto.style.setProperty("--photo-lag", photoCurrent.toFixed(2) + "px");
      if (Math.abs(photoTarget - photoCurrent) > 0.12) stillMoving = true;
    }
    heroLagLayers.forEach(layer => {
      layer.current += (layer.target - layer.current) * layer.ease;
      if (Math.abs(layer.target - layer.current) < 0.12) layer.current = layer.target;
      layer.element.style.setProperty("--hero-lag-y", layer.current.toFixed(2) + "px");
      if (Math.abs(layer.target - layer.current) > 0.12) stillMoving = true;
    });
    if (stillMoving) {
      window.requestAnimationFrame(drawPhotoLag);
    } else {
      photoAnimating = false;
    }
  }
  function syncPhotoTarget() {
    if (!heroTrack || reduced.matches) return;
    const rect = heroTrack.getBoundingClientRect();
    const height = Math.max(1, rect.height);
    const relativeScroll = bounded(-rect.top / height) * height;

    // The original photographic lag is unchanged on desktop.
    photoTarget = relativeScroll * .22;
    // Long mobile hero layouts have a shorter image frame: clamp the
    // travel within the image's 90%-overscanned, overflow-hidden mask.
    if (heroPhoto && window.innerWidth <= 760) {
      const frame = heroPhoto.closest(".custo-hero-photo");
      if (frame) photoTarget = Math.min(photoTarget, frame.clientHeight * .39);
    }

    heroLagLayers.forEach(layer => {
      // All layers lag after the photo in their own depth plane, instead of
      // pinning the entire hero or blocking document scroll.
      layer.target = relativeScroll * layer.speed;
    });
    if (!photoAnimating) {
      photoAnimating = true;
      window.requestAnimationFrame(drawPhotoLag);
    }
  }
  function updateGalleryFallback() {
    galleryFramePending = false;
    if (!gallery || reduced.matches || landing.classList.contains("has-gsap")) return;
    const rect = gallery.getBoundingClientRect();
    const t = bounded((window.innerHeight - rect.top) / Math.max(1, rect.height + window.innerHeight));
    programs.forEach((card, i) => {
      const k = t * (i % 2 === 0 ? -1 : 1);
      card.style.transform = "translate3d(" + (k * 14).toFixed(2) + "px," + (-t * 9).toFixed(2) + "px,0) rotate(" + (k * 4).toFixed(2) + "deg)";
    });
    experts.forEach((card, i) => {
      const k = t * (i % 2 === 0 ? 1 : -1);
      card.style.transform = "translate3d(" + (k * 12).toFixed(2) + "px," + (t * 7).toFixed(2) + "px,0) rotate(" + (k * 4).toFixed(2) + "deg)";
    });
  }
  function onScroll() {
    syncPhotoTarget();
    if (!galleryFramePending) {
      galleryFramePending = true;
      window.requestAnimationFrame(updateGalleryFallback);
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });
  onScroll();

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
    // Deliberately no GSAP pin or scrub on the hero: photo-only lag is driven
    // above with a damped requestAnimationFrame loop, even if GSAP is absent.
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
          end: () => "+=" + Math.round(window.innerHeight * .55),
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
  });

  mm.add(touchLayout, () => {
    // The same damped photo-only parallax is active on mobile. Keep touch
    // scrolling native and leave the existing short gallery tilt intact.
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