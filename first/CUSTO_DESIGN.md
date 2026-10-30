# MyFit × Custo — UI & Motion Reference

Source: user-provided Custo Style Reference and https://custo.io/ (reviewed 2026-10-30). This is a MyFit-specific design adaptation, not Custo branding, assets or product imagery.

## Identity
- Gunmetal canvas `#9ea29f` for full-bleed hero and introductory gallery pages.
- White `#ffffff` for reading sections, graphite `#4b514d` for feature panels.
- Black `#000000` for headings and hairline borders; steel `#8e9194` for muted copy.
- Flat matte surfaces, 1px borders, 8px images and cards, outlined pill actions. No gradients, colored badges, or card shadows.
- DM Sans (the documented PP Neue Montreal substitute) for Latin wordmarks; Vazirmatn for Farsi. Large geometric sans headline, no editorial serif.
- 1280px container, ~110px vertical section rhythm, 24px image gutter.

## Original photography retained
- Homepage: `hero-desktop-night.webp`, `hero-mobile.webp`.
- Gallery: `programs/hero-day.webp`, `experts/experts-hero-day.webp`, `articles/articles-hero-day.webp`.
- Feature bands: `programs/featured-day.webp`, `programs/finder-day.webp`, `experts/experts-cta-day.webp`, `articles/articles-hero-day.webp`.
- Directory pages: existing program card and expert profile images.
- Auth: existing `login-image.webp`, `signup-image.webp`.

## Motion language
- Scroll-pinned, full-height landing hero; photograph and gigantic MYFIT® wordmark move on scroll, while introductory copy fades.
- Image-led gallery reveals using IntersectionObserver, rAF-throttled scroll calculations, and transforms/opacity.
- Sticky process image and four steps, active row changes while scrolling.
- Header transitions from white-on-transparent hero to black-on-white when scrolling.
- Native scrolling; no scroll-jacking; no external animation runtime. On `prefers-reduced-motion`, effects are disabled and content is immediately visible.
- Responsive: horizontal photo strip on phones, stacked photo/text sections, accessible mobile navigation.

## Existing application
Django URLs, authentication forms and CSRF, profile data, program detail links, expert links and dashboard content remain integrated. Legacy deep pages keep backend-specific markup and receive shared surface styling; they are not claimed to be pixel-identical replicas of the Custo public landing.


## Motion revision — cinematic scroll (2026-10-30)
The earlier CSS-variable parallax lacked a time-linked motion sequence. The homepage now uses GSAP ScrollTrigger with a pinned, scrubbed hero timeline and a pinned horizontal gallery on desktop. Scroll distance directly controls photo zoom, wordmark scale and displacement, copy exit, canvas color transition and the next chapter title. Subsequent imagery uses clip-mask reveal and scale scrubbing. The multi-step process tracks the active row as it crosses the reading line.

- Pin sequences require the public GSAP 3.12.5 core and ScrollTrigger runtime loaded via jsDelivr. No source code or assets have been copied from Custo.
- Offline/CDN failure: original native-scroll CSS-variable parallax and IntersectionObserver reveals are used, with functioning menus, authentication visibility and filters.
- Mobile: native document scroll, short parallax; photo gallery stays touch-scrollable rather than pinned.
- Reduced motion: GSAP effects disabled and CSS reveals suppressed.
- Source caveat: full source JavaScript of custo.io was not publicly accessible for inspection in this chat; fidelity is an implementation of the observed visual/motion grammar, not an audited reproduction of its proprietary code.

### Smooth scroll integration
On desktop home views with motion allowed, Lenis 1.3.27 optionally provides wheel inertia. It runs on the GSAP ticker (seconds converted to milliseconds) and emits position updates to ScrollTrigger; no competing requestAnimationFrame loop. It respects native touch and reduced motion. Failure to load Lenis never disables the pinned GSAP timeline or native navigation.
