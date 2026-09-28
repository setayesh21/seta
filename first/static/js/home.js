document.addEventListener('DOMContentLoaded', function () {
    var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // Reveal sections as they enter the viewport.
    var revealTargets = document.querySelectorAll(
        '.features-section, .popular-programs-section, .how-it-works-section, .experts-section, .progress-section, .articles-section, #faq, #problem-solution, .cta-section'
    );

    if (!reducedMotion && 'IntersectionObserver' in window) {
        var observer = new IntersectionObserver(function (entries, obs) {
            entries.forEach(function (entry) {
                if (!entry.isIntersecting) return;

                entry.target.classList.add('is-visible');
                obs.unobserve(entry.target);
            });
        }, {
            threshold: 0.12,
            rootMargin: '0px 0px -30px 0px'
        });

        revealTargets.forEach(function (section) {
            section.classList.add('reveal-section');
            observer.observe(section);
        });
    } else {
        revealTargets.forEach(function (section) {
            section.classList.add('is-visible');
        });
    }

    // Subtle mouse parallax for the desktop hero image.
    var hero = document.querySelector('.hero-desktop');
    var heroImage = hero ? hero.querySelector('.hero-image') : null;

    if (
        hero &&
        heroImage &&
        !reducedMotion &&
        window.matchMedia('(min-width: 769px)').matches
    ) {
        hero.addEventListener('mousemove', function (event) {
            var rect = hero.getBoundingClientRect();

            var x = (event.clientX - rect.left) / rect.width - 0.5;
            var y = (event.clientY - rect.top) / rect.height - 0.5;

            heroImage.style.transform =
                'scale(1.035) translate(' +
                (x * -8).toFixed(2) +
                'px,' +
                (y * -5).toFixed(2) +
                'px)';
        });

        hero.addEventListener('mouseleave', function () {
            heroImage.style.transform = '';
        });
    }

    // Back-to-top button.
    var backToTop = document.getElementById('back-to-top');

    if (backToTop) {
        var syncBackToTop = function () {
            backToTop.classList.toggle('show', window.scrollY > 520);
        };

        syncBackToTop();

        window.addEventListener('scroll', syncBackToTop, {
            passive: true
        });

        backToTop.addEventListener('click', function () {
            window.scrollTo({
                top: 0,
                behavior: reducedMotion ? 'auto' : 'smooth'
            });
        });
    }
});