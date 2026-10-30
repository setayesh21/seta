/* Custo-inspired MyFit motion system — dependency-free, scroll-linked, accessible. */
(() => {
  'use strict';
  const doc = document.documentElement;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const header = document.getElementById('custo-header');
  const menu = document.getElementById('custo-menu-toggle');
  const nav = document.getElementById('custo-nav');
  const topButton = document.getElementById('back-to-top');
  const hero = document.querySelector('[data-scroll-hero]');
  const heroTrack = hero && hero.closest('.custo-hero-track');
  const processPhoto = document.querySelector('[data-process-photo]');
  const steps = Array.from(document.querySelectorAll('[data-step]'));
  let rafPending = false;
  const clamp = (n, min = 0, max = 1) => Math.min(max, Math.max(min, n));

  function closeMenu() {
    if (!header || !menu) return;
    header.classList.remove('menu-open');
    menu.setAttribute('aria-expanded', 'false');
    menu.setAttribute('aria-label', 'باز کردن منو');
  }
  if (menu && header) {
    menu.addEventListener('click', () => {
      const expanded = header.classList.toggle('menu-open');
      menu.setAttribute('aria-expanded', String(expanded));
      menu.setAttribute('aria-label', expanded ? 'بستن منو' : 'باز کردن منو');
    });
    nav && nav.addEventListener('click', e => {
      if (e.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
    document.addEventListener('click', e => {
      if (!header.contains(e.target)) closeMenu();
    });
  }

  function measureScroll() {
    rafPending = false;
    const y = window.scrollY || 0;
    if (header) header.classList.toggle('is-scrolled', y > 65);
    if (topButton) topButton.classList.toggle('show', y > 700);
    if (heroTrack && !reduced.matches) {
      const rect = heroTrack.getBoundingClientRect();
      const travel = Math.max(1, heroTrack.offsetHeight - window.innerHeight);
      const p = clamp(-rect.top / travel);
      hero.style.setProperty('--hero-p', p.toFixed(4));
    } else if (hero) {
      hero.style.setProperty('--hero-p', '0');
    }
    if (processPhoto && !reduced.matches) {
      const rect = processPhoto.getBoundingClientRect();
      const relative = clamp((window.innerHeight - rect.top) / (window.innerHeight + rect.height));
      processPhoto.style.setProperty('--process-scale', (1.055 - relative * .055).toFixed(3));
    }
  }
  function requestMeasure() {
    if (rafPending) return;
    rafPending = true;
    window.requestAnimationFrame(measureScroll);
  }
  window.addEventListener('scroll', requestMeasure, { passive: true });
  window.addEventListener('resize', requestMeasure, { passive: true });
  reduced.addEventListener && reduced.addEventListener('change', requestMeasure);
  requestMeasure();

  if (topButton) {
    topButton.addEventListener('click', () => window.scrollTo({top: 0, behavior: reduced.matches ? 'instant' : 'smooth'}));
  }

  if (!reduced.matches && 'IntersectionObserver' in window) {
    doc.classList.add('js-motion');
    const items = Array.from(document.querySelectorAll('[data-reveal]'));
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-revealed');
        observer.unobserve(entry.target);
      });
    }, { threshold: .08, rootMargin: '0px 0px -25px 0px' });
    items.forEach(el => {
      el.classList.add('will-reveal');
      revealObserver.observe(el);
    });
  }

  if (steps.length && 'IntersectionObserver' in window) {
    const stepObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          steps.forEach(s => s.classList.toggle('is-active', s === entry.target));
        }
      });
    }, { rootMargin: '-25% 0px -40% 0px' });
    steps.forEach(s => stepObserver.observe(s));
  }

  // Shared password reveal control for login and signup.
  document.querySelectorAll('.password-toggle[data-target]').forEach(button => {
    button.addEventListener('click', () => {
      const input = document.getElementById(button.dataset.target);
      if (!input) return;
      const visible = input.type === 'password';
      input.type = visible ? 'text' : 'password';
      button.setAttribute('aria-pressed', String(visible));
      button.setAttribute('aria-label', visible ? 'مخفی کردن رمز عبور' : 'نمایش رمز عبور');
      const icon = button.querySelector('i');
      if (icon) {
        icon.classList.toggle('fa-eye', !visible);
        icon.classList.toggle('fa-eye-slash', visible);
      }
    });
  });

  document.querySelectorAll('[data-filter]').forEach(button => {
    button.addEventListener('click', () => {
      const value = button.getAttribute('data-filter');
      const group = button.closest('[data-filter-group]');
      const scope = group && document.querySelector(group.getAttribute('data-target') || '');
      if (!scope) return;
      group.querySelectorAll('[data-filter]').forEach(b => {
        const active = b === button;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', String(active));
      });
      scope.querySelectorAll('[data-category]').forEach(card => {
        card.hidden = value !== 'all' && card.getAttribute('data-category') !== value;
      });
    });
  });
})();