# MyFit × Custo — UI & Motion Reference

Source: user-provided Custo Style Reference and https://custo.io/ (reviewed 2026-10-30). This is a MyFit-specific design adaptation, not Custo branding, assets or product imagery.

## Identity
- Gunmetal canvas \`#9ea29f\` for full-bleed hero and introductory gallery pages.
- White \`#ffffff\` for reading sections, graphite \`#4b514d\` for feature panels.
- Black \`#000000\` for headings and hairline borders; steel \`#8e9194\` for muted copy.
- Flat matte surfaces, 1px borders, 8px images and cards, outlined pill actions. No gradients, colored badges, or card shadows.
- DM Sans (the documented PP Neue Montreal substitute) for Latin wordmarks; Vazirmatn for Farsi. Large geometric sans headline, no editorial serif.
- 1280px container, ~110px vertical section rhythm, 24px image gutter.

## Original photography retained
- Homepage: \`hero-desktop-night.webp\`, \`hero-mobile.webp\`.
- Gallery: \`programs/hero-day.webp\`, \`experts/experts-hero-day.webp\`, \`articles/articles-hero-day.webp\`.
- Feature bands: \`programs/featured-day.webp\`, \`programs/finder-day.webp\`, \`experts/experts-cta-day.webp\`, \`articles/articles-hero-day.webp\`.
- Directory pages: existing program card and expert profile images.
- Auth: existing \`login-image.webp\`, \`signup-image.webp\`.

## Motion language
- Scroll-pinned, full-height landing hero; photograph and gigantic MYFIT® wordmark move on scroll, while introductory copy fades.
- Image-led gallery reveals using IntersectionObserver, rAF-throttled scroll calculations, and transforms/opacity.
- Sticky process image and four steps, active row changes while scrolling.
- Header transitions from white-on-transparent hero to black-on-white when scrolling.
- Native scrolling; no scroll-jacking; no external animation runtime. On \`prefers-reduced-motion\`, effects are disabled and content is immediately visible.
- Responsive: horizontal photo strip on phones, stacked photo/text sections, accessible mobile navigation.

## Existing application
Django URLs, authentication forms and CSRF, profile data, program detail links, expert links and dashboard content remain integrated. Legacy deep pages keep backend-specific markup and receive shared surface styling; they are not claimed to be pixel-identical replicas of the Custo public landing.
