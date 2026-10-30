/* MyFit motion choreography: scroll-driven timelines, native fallback, accessible controls.
   Visual language adapted from the public Custo reference. Not Custo's proprietary source code.
   GSAP and ScrollTrigger are loaded by the shared Django base; fallback works without CDNs. */
(() => {
  "use strict";

  const root = document.documentElement;
  const body = document.body;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const header = document.getElementById("custo-header");
  const menu = document.getElementById("custo-menu-toggle");
  const nav = document.getElementById("custo-nav");
  const backToTop = document.getElementById("back-to-top");
  const hero = document.querySelector("[data-scroll-hero]");
  const heroTrack = hero && hero.closest(".custo-hero-track");
  const clamp = (n, min = 0, max = 1) => Math.min(max, Math.max(min, n));
  let scheduled = false;

  // Keep UI behavior independent of the animation CDN.
  function closeMenu() {
    if (!header || !menu) return;
    header.classList.remove("menu-open");
    menu.setAttribute("aria-expanded", "false");
    menu.setAttribute("aria-label", "باز کردن منو");
  }
  if (menu && header) {
    menu.addEventListener("click", () => {
      const expanded = header.classList.toggle("menu-open");
      menu.setAttribute("aria-expanded", String(expanded));
      menu.setAttribute("aria-label", expanded ? "بستن منو" : "باز کردن منو");
    });
    if (nav) nav.addEventListener("click", event => {
      if (event.target.closest("a")) closeMenu();
    });
    document.addEventListener("keydown", event => {
      if (event.key === "Escape") closeMenu();
    });
    document.addEventListener("click", event => {
      if (!header.contains(event.target)) closeMenu();
    });
  }
  if (backToTop) {
    backToTop.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: reduced.matches ? "instant" : "smooth" });
    });
  }
  document.querySelectorAll(".password-toggle[data-target]").forEach(button => {
    button.addEventListener("click", () => {
      const input = document.getElementById(button.dataset.target);
      if (!input) return;
      const visible = input.type === "password";
      input.type = visible ? "text" : "password";
      button.setAttribute("aria-pressed", String(visible));
      button.setAttribute("aria-label", visible ? "مخفی کردن رمز عبور" : "نمایش رمز عبور");
      const icon = button.querySelector("i");
      if (icon) {
        icon.classList.toggle("fa-eye", !visible);
        icon.classList.toggle("fa-eye-slash", visible);
      }
    });
  });
  document.querySelectorAll("[data-filter]").forEach(button => {
    button.addEventListener("click", () => {
      const group = button.closest("[data-filter-group]");
      const target = group && group.getAttribute("data-target");
      const scope = target && document.querySelector(target);
      if (!scope) return;
      const value = button.dataset.filter;
      group.querySelectorAll("[data-filter]").forEach(filter => {
        const selected = filter === button;
        filter.classList.toggle("is-active", selected);
        filter.setAttribute("aria-pressed", String(selected));
      });
      scope.querySelectorAll("[data-category]").forEach(card => {
        card.hidden = value !== "all" && card.dataset.category !== value;
      });
    });
  });

  let usingGsap = false;
  function updateNativeScrollState() {
    scheduled = false;
    const y = window.scrollY || window.pageYOffset || 0;
    if (header) header.classList.toggle("is-scrolled", y > 65);
    if (backToTop) backToTop.classList.toggle("show", y > 700);

    // Retain the original CSS-driven parallax if the animation CDN is unavailable.
    if (!usingGsap && heroTrack && !reduced.matches) {
      const trackRect = heroTrack.getBoundingClientRect();
      const travel = Math.max(1, heroTrack.offsetHeight - window.innerHeight);
      const progress = clamp(-trackRect.top / travel);
      hero.style.setProperty("--hero-p", progress.toFixed(4));
    }
  }
  function queueScrollUpdate() {
    if (scheduled) return;
    scheduled = true;
    window.requestAnimationFrame(updateNativeScrollState);
  }
  window.addEventListener("scroll", queueScrollUpdate, { passive: true });
  window.addEventListener("resize", queueScrollUpdate, { passive: true });
  queueScrollUpdate();

  function initFallbackMotion() {
    if (reduced.matches || !("IntersectionObserver" in window)) return;
    root.classList.add("js-motion");
    const observer = new IntersectionObserver((entries, self) => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-revealed");
        self.unobserve(entry.target);
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -24px 0px" });
    document.querySelectorAll("[data-reveal]").forEach(element => {
      element.classList.add("will-reveal");
      observer.observe(element);
    });
  }

  const gsap = window.gsap;
  const ScrollTrigger = window.ScrollTrigger;
  if (!gsap || !ScrollTrigger || reduced.matches) {
    initFallbackMotion();
    return;
  }

  gsap.registerPlugin(ScrollTrigger);
  usingGsap = true;
  body.classList.add("motion-gsap");
  const mm = gsap.matchMedia();
  const desktopQuery = "(min-width: 801px) and (prefers-reduced-motion: no-preference)";
  const mobileQuery = "(max-width: 800px) and (prefers-reduced-motion: no-preference)";
  const motionQuery = "(prefers-reduced-motion: no-preference)";

  // 01 — Main cinematic sequence. The scene stays fixed while its
  // photo, copy, giant wordmark and next-scene title scrub through distinct beats.
  mm.add(desktopQuery, () => {
    if (!hero || !heroTrack) return;
    const photo = hero.querySelector("[data-hero-photo]");
    const wordmark = hero.querySelector("[data-hero-wordmark]");
    const intro = hero.querySelectorAll("[data-hero-intro]");
    const outro = hero.querySelector("[data-hero-outro]");

    gsap.set(wordmark, { xPercent: -50, yPercent: 0, x: 0, y: 0, scale: 1 });
    gsap.set(photo, { x: 0, yPercent: 0, scale: 1.08 });
    // Lenis provides the missing soft inertial scroll, synchronised to
    // ScrollTrigger's single animation ticker. It is optional and desktop-only.
    let smooth = null;
    let smoothTick = null;
    if (window.Lenis && gsap.ticker) {
      try {
        smooth = new window.Lenis({
          autoRaf: false, lerp: 0.11, smoothWheel: true,
          syncTouch: false, anchors: true, allowNestedScroll: true
        });
        smooth.on("scroll", ScrollTrigger.update);
        smoothTick = time => smooth.raf(time * 1000);
        gsap.ticker.add(smoothTick);
        gsap.ticker.lagSmoothing(0);
      } catch (error) {
        // Native scrolling remains fully functional if Lenis is blocked.
        if (smooth) smooth.destroy();
        smooth = null;
        smoothTick = null;
      }
    }
    if (outro) gsap.set(outro, { autoAlpha: 0, y: 90 });
    const scene = gsap.timeline({
      defaults: { ease: "none" },
      scrollTrigger: {
        id: "myfit-hero-film",
        trigger: heroTrack,
        start: "top top",
        end: () => "+=" + Math.round(window.innerHeight * 1.55),
        pin: hero,
        pinSpacing: true,
        scrub: 0.85,
        anticipatePin: 1,
        invalidateOnRefresh: true
      }
    });
    scene
      .to(intro, { y: -140, autoAlpha: 0, duration: 0.42 }, 0)
      .to(photo, { yPercent: -11, xPercent: -8, scale: 1.24, duration: 0.55 }, 0)
      .to(wordmark, { y: -110, x: -50, scale: 1.36, duration: 0.50 }, 0.06)
      .to(hero, { backgroundColor: "#ffffff", duration: 0.42 }, 0.52)
      .to(photo, { yPercent: -23, xPercent: -5, scale: 0.88, autoAlpha: 0, duration: 0.45 }, 0.55)
      .to(wordmark, { y: -220, autoAlpha: 0, duration: 0.32 }, 0.54);
    if (outro) {
      scene.to(outro, { autoAlpha: 1, y: 0, duration: 0.28 }, 0.62)
        .to(outro, { y: -35, autoAlpha: 0, duration: 0.14 }, 0.92);
    }

    // 02 — A real horizontal gallery driven by vertical scroll.
    // The last card aligns with the container edge, with no ghost padding.
    const galleryShell = document.querySelector(".custo-gallery-wrap");
    const gallery = galleryShell && galleryShell.querySelector("[data-gallery]");
    if (gallery) {
      const distance = () => Math.max(0, gallery.scrollWidth - window.innerWidth);
      if (distance() > 100) {
        gsap.fromTo(gallery, { x: 0 }, {
          x: () => -distance(),
          ease: "none",
          scrollTrigger: {
            id: "myfit-photo-gallery",
            trigger: galleryShell,
            start: "top top",
            end: () => "+=" + Math.round(distance() * 1.15),
            pin: galleryShell,
            scrub: 0.9,
            anticipatePin: 1,
            invalidateOnRefresh: true
          }
        });
      }
    }

    // 03 — Depth from the image itself, not shadows or decorative effects.
    const feature = document.querySelector(".custo-feature-dark");
    const featureImage = feature && feature.querySelector(".custo-feature-image");
    if (featureImage) {
      gsap.fromTo(featureImage,
        { clipPath: "inset(17% 12% 17% 12% round 8px)" },
        { clipPath: "inset(0% 0% 0% 0% round 8px)", ease: "none",
          scrollTrigger: { trigger: feature, start: "top 85%", end: "center 54%", scrub: 0.7 }
        });
      gsap.fromTo(featureImage.querySelector("img"), { scale: 1.2 },
        { scale: 1, ease: "none",
          scrollTrigger: { trigger: feature, start: "top 85%", end: "center 54%", scrub: 0.7 }
        });
    }

    return () => {
      if (smoothTick) gsap.ticker.remove(smoothTick);
      if (smooth) smooth.destroy();
      if (hero) hero.style.removeProperty("--hero-p");
    };
  });

  // Mobile keeps native document scrolling and a shorter cinematic parallax.
  mm.add(mobileQuery, () => {
    if (!hero || !heroTrack) return;
    const photo = hero.querySelector("[data-hero-photo]");
    const wordmark = hero.querySelector("[data-hero-wordmark]");
    if (!photo || !wordmark) return;
    gsap.fromTo(photo, { yPercent: 0, scale: 1.02 }, {
      yPercent: -14, scale: 1.16, ease: "none",
      scrollTrigger: { trigger: heroTrack, start: "top top", end: "bottom top", scrub: 0.6 }
    });
    gsap.fromTo(wordmark, { y: 0, autoAlpha: 1 }, {
      y: -120, autoAlpha: 0.18, ease: "none",
      scrollTrigger: { trigger: heroTrack, start: "top top", end: "bottom top", scrub: 0.6 }
    });
  });

  // 04 — Text and image reveals are tied to precise viewport crossing,
  // rather than relying on a one-size-fits-all CSS animation.
  mm.add(motionQuery, () => {
    gsap.utils.toArray("[data-reveal]:not(.custo-gallery-card)").forEach(item => {
      gsap.fromTo(item, { y: 48, autoAlpha: 0 }, {
        y: 0, autoAlpha: 1, duration: 0.95, ease: "power3.out",
        scrollTrigger: {
          trigger: item, start: "top 92%",
          toggleActions: "play none none none",
          once: true
        }
      });
    });

    // 05 — The progress image remains sticky while individual steps
    // become the active story chapter as they cross the reading line.
    const process = document.querySelector(".custo-process");
    const processImage = process && process.querySelector("[data-process-photo] img");
    if (processImage) {
      gsap.fromTo(processImage, { scale: 1.12, yPercent: -5 }, {
        scale: 1, yPercent: 5, ease: "none",
        scrollTrigger: { trigger: process, start: "top 85%", end: "bottom 15%", scrub: 0.65 }
      });
    }
    const steps = gsap.utils.toArray("[data-step]");
    steps.forEach((step, index) => {
      ScrollTrigger.create({
        trigger: step,
        start: "top 62%",
        end: "bottom 38%",
        onToggle(self) {
          if (self.isActive) steps.forEach((item, i) => item.classList.toggle("is-active", index === i));
        }
      });
    });

    // Subtle reveal of framed photography as it enters the viewport.
    gsap.utils.toArray(".custo-photo-card img, .custo-last-image img").forEach(img => {
      gsap.fromTo(img, { scale: 1.075 }, {
        scale: 1, ease: "none",
        scrollTrigger: { trigger: img, start: "top 95%", end: "bottom 35%", scrub: 0.7 }
      });
    });
  });

  // Image dimensions and webfont loading can alter the pin distances.
  window.addEventListener("load", () => ScrollTrigger.refresh(), { once: true });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => ScrollTrigger.refresh());
  if (reduced.addEventListener) {
    reduced.addEventListener("change", () => window.location.reload(), { once: true });
  }
})();